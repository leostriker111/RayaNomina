"""
Registro electrónico de jornada (art. 132-XXXIV LFT, obligatorio desde 2027) con un
ESCÁNER DE CÓDIGOS QR y Excel (entrevista, pregunta 9).

Cómo funciona en la panadería
-----------------------------
Cada trabajador trae un gafete con un código QR que dice, por ejemplo, RAYA-T0008.
El escáner QR se conecta por USB y se comporta como un TECLADO: al leer el gafete
"escribe" el texto y oprime Enter. En la computadora de la entrada hay un Excel abierto
con dos columnas, y cada lectura queda en un renglón:

    fecha_hora            codigo
    19/10/2026 05:58:12   RAYA-T0008
    19/10/2026 14:03:40   RAYA-T0008

(La fecha y hora la pone Excel con una macro o con Ctrl+Shift+; al capturar.) No hace
falta ningún programa del fabricante: por eso funciona con cualquier escáner y con
cualquier hoja de cálculo que guarde en .xlsx o .csv.

También se acepta el formato "jornada" de los relojes checadores comunes, que ya trae
la entrada y la salida en el mismo renglón: numero_empleado, fecha, entrada, salida.

De las MARCAS a la JORNADA
--------------------------
Las lecturas de cada trabajador se recorren en orden de hora: la primera abre una
jornada (entrada) y la siguiente la cierra (salida). Así funcionan los turnos de noche
(entra a las 22:00 del lunes y sale a las 06:00 del martes), que se perderían si se
agrupara por día. Dos lecturas con menos de 2 minutos de diferencia son el mismo gafete
leído dos veces. Una jornada abierta más de 16 horas se da por no cerrada.
"""
import csv
import io
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from pathlib import Path

import psycopg
import qrcode
from openpyxl import Workbook, load_workbook
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from raya import ajustes, almacen
from raya.nomina import ErrorDeNomina

PREFIJO_GAFETE = "RAYA-"
LECTURA_REPETIDA = timedelta(minutes=2)
JORNADA_MAXIMA = timedelta(hours=16)
TOLERANCIA_RETARDO = timedelta(minutes=10)
MINIMO_HORA_EXTRA = Decimal("0.5")           # menos de media hora no se propone como hora extra


class Checador:
    def __init__(self, sesion):
        self.sesion = sesion

    def _conectar(self):
        conexion = psycopg.connect(**ajustes.BASE_NOMINA)
        conexion.execute("SELECT set_config('raya.id_usuario', %s, false)", (str(self.sesion.id_usuario),))
        return conexion

    def _exigir(self):
        if not (self.sesion.puede("INCIDENCIAS_CAPTURAR") or self.sesion.puede("INCIDENCIAS_APROBAR")):
            raise ErrorDeNomina("Tu rol no maneja asistencia.")

    def _empleados_permitidos(self, conexion):
        """numero_empleado -> id_empleado. El supervisor, solo los de sus áreas; RH, todos."""
        if self.sesion.puede("INCIDENCIAS_APROBAR"):
            filas = conexion.execute("SELECT numero_empleado, id_empleado FROM empleado WHERE id_empresa = %s "
                                     "AND estatus = 'ACTIVO'", (self.sesion.id_empresa,)).fetchall()
        else:
            filas = conexion.execute(
                "SELECT e.numero_empleado, e.id_empleado FROM empleado e "
                "JOIN area_supervisor s ON s.id_area = e.id_area WHERE s.id_usuario = %s AND e.estatus = 'ACTIVO'",
                (self.sesion.id_usuario,)).fetchall()
        return dict(filas)

    # ------------------------------------------------------------------ importar
    def importar(self, ruta):
        """
        RF-INC-01. Lee el archivo, arma las jornadas y las guarda. El archivo original se
        guarda en el almacén (categoría CHECADOR): es la evidencia del registro.
        Regresa un resumen: jornadas guardadas, abiertas y códigos que no se reconocieron.
        """
        self._exigir()
        ruta = Path(ruta)
        renglones = leer_renglones(ruta)
        if not renglones:
            raise ErrorDeNomina("El archivo no tiene renglones.")
        with self._conectar() as conexion:
            permitidos = self._empleados_permitidos(conexion)
            if "fecha_hora" in renglones[0] and "codigo" in renglones[0]:
                jornadas, abiertas, desconocidos = jornadas_desde_marcas(renglones, permitidos)
            elif {"numero_empleado", "fecha", "entrada"} <= set(renglones[0]):
                jornadas, abiertas, desconocidos = jornadas_desde_reloj(renglones, permitidos)
            else:
                raise ErrorDeNomina("No reconozco las columnas. Se esperan «fecha_hora, codigo» (escáner QR) o "
                                    "«numero_empleado, fecha, entrada, salida» (reloj checador).")
            for id_empleado, entrada, salida in jornadas:
                conexion.execute(
                    "INSERT INTO registro_jornada (id_empleado, fecha, entrada, salida, origen) "
                    "VALUES (%s, %s, %s, %s, 'CHECADOR') "
                    "ON CONFLICT (id_empleado, entrada) DO UPDATE SET salida = EXCLUDED.salida",
                    (id_empleado, entrada.date(), entrada, salida))
            rfc = conexion.execute("SELECT rfc FROM empresa WHERE id_empresa = %s",
                                   (self.sesion.id_empresa,)).fetchone()[0]
            almacen.guardar(conexion, self.sesion.id_empresa, rfc, date.today().year, "CHECADOR",
                            f"{datetime.now():%Y%m%d_%H%M%S}_{ruta.name}", ruta.read_bytes(),
                            "application/octet-stream", self.sesion.id_usuario)
        return {"jornadas": len(jornadas), "abiertas": abiertas, "desconocidos": sorted(desconocidos)}

    # ------------------------------------------------------------------ proponer incidencias
    def proponer_incidencias(self, inicio, fin):
        """
        RF-INC-02. Compara cada día laborable del rango contra el turno del trabajador y
        PROPONE (no captura) faltas, retardos y horas extra. El supervisor revisa la lista
        y captura las que procedan: la máquina sugiere, una persona decide.
        """
        self._exigir()
        propuestas = []
        with self._conectar() as conexion:
            permitidos = set(self._empleados_permitidos(conexion).values())
            turnos = conexion.execute(
                "SELECT e.id_empleado, e.numero_empleado, e.nombre || ' ' || e.primer_apellido, t.hora_entrada, "
                "       t.horas_diarias, t.dia_descanso, e.fecha_ingreso "
                "FROM empleado e JOIN turno t ON t.id_turno = e.id_turno WHERE e.id_empresa = %s "
                "AND e.estatus = 'ACTIVO'", (self.sesion.id_empresa,)).fetchall()
            jornadas = defaultdict(list)
            for id_empleado, fecha, entrada, salida in conexion.execute(
                    "SELECT id_empleado, fecha, entrada, salida FROM registro_jornada "
                    "WHERE fecha BETWEEN %s AND %s", (inicio, fin)):
                jornadas[(id_empleado, fecha)].append((entrada, salida))
            ya_capturadas = {(i, f, t) for i, f, t in conexion.execute(
                "SELECT id_empleado, fecha, clave_tipo FROM incidencia WHERE fecha BETWEEN %s AND %s "
                "AND estado <> 'RECHAZADA'", (inicio, fin))}
            festivos = {f for (f,) in conexion.execute("SELECT fecha FROM dia_festivo WHERE fecha BETWEEN %s AND %s",
                                                       (inicio, fin))}
        for id_empleado, numero, nombre, hora_entrada, horas_turno, descanso, ingreso in turnos:
            if id_empleado not in permitidos:
                continue
            dia = inicio
            while dia <= fin:
                propuesta = _revisar_dia(id_empleado, dia, hora_entrada, horas_turno, descanso, ingreso,
                                         jornadas.get((id_empleado, dia), []), festivos)
                for tipo, cantidad, motivo in propuesta:
                    if (id_empleado, dia, tipo) not in ya_capturadas:
                        propuestas.append({"id_empleado": id_empleado, "empleado": f"{numero} {nombre}",
                                           "fecha": dia, "tipo": tipo, "cantidad": cantidad, "motivo": motivo})
                dia += timedelta(days=1)
        return propuestas

    # ------------------------------------------------------------------ gafetes y exportación
    def gafetes_pdf(self, destino):
        """Hoja carta con gafetes de 85 × 54 mm (tamaño credencial), con nombre y código QR."""
        self._exigir()
        with self._conectar() as conexion:
            empleados = conexion.execute(
                "SELECT e.numero_empleado, e.nombre || ' ' || e.primer_apellido, a.nombre FROM empleado e "
                "JOIN area a ON a.id_area = e.id_area WHERE e.id_empresa = %s AND e.estatus = 'ACTIVO' "
                "ORDER BY e.numero_empleado", (self.sesion.id_empresa,)).fetchall()
            empresa = conexion.execute("SELECT coalesce(nombre_comercial, razon_social) FROM empresa "
                                       "WHERE id_empresa = %s", (self.sesion.id_empresa,)).fetchone()[0]
        hoja = canvas.Canvas(str(destino), pagesize=letter)
        ancho, alto = 85 * mm, 54 * mm
        margen_x, margen_y = 18 * mm, 15 * mm
        por_hoja = 8
        for indice, (numero, nombre, area) in enumerate(empleados):
            if indice and indice % por_hoja == 0:
                hoja.showPage()
            columna, fila = indice % 2, (indice % por_hoja) // 2
            x = margen_x + columna * (ancho + 6 * mm)
            y = letter[1] - margen_y - (fila + 1) * (alto + 6 * mm)
            _dibujar_gafete(hoja, x, y, ancho, alto, empresa, numero, nombre, area)
        hoja.save()
        return len(empleados)

    def exportar_registro(self, inicio, fin, destino):
        """El registro de jornada a Excel: es lo que se le entrega a un inspector del trabajo."""
        self._exigir()
        with self._conectar() as conexion:
            filas = conexion.execute(
                "SELECT e.numero_empleado, e.nombre || ' ' || e.primer_apellido, r.fecha, r.entrada, r.salida, "
                "       round(extract(epoch FROM r.salida - r.entrada) / 3600.0, 2), r.origen "
                "FROM registro_jornada r JOIN empleado e USING (id_empleado) "
                "WHERE r.fecha BETWEEN %s AND %s AND e.id_empresa = %s ORDER BY e.numero_empleado, r.entrada",
                (inicio, fin, self.sesion.id_empresa)).fetchall()
        libro = Workbook()
        hoja = libro.active
        hoja.title = "Registro de jornada"
        hoja.append(["Número", "Nombre", "Fecha", "Entrada", "Salida", "Horas", "Origen"])
        for fila in filas:
            hoja.append(list(fila))
        libro.save(destino)
        return len(filas)


# =============================================================================
#  Funciones puras (sin base de datos): se prueban con datos hechos a mano
# =============================================================================

def leer_renglones(ruta):
    """Excel (.xlsx) o CSV a una lista de diccionarios con los encabezados en minúsculas."""
    ruta = Path(ruta)
    if ruta.suffix.lower() == ".xlsx":
        hoja = load_workbook(ruta, read_only=True, data_only=True).active
        filas = list(hoja.iter_rows(values_only=True))
    elif ruta.suffix.lower() == ".csv":
        texto = ruta.read_bytes().decode("utf-8-sig", errors="replace")
        filas = list(csv.reader(io.StringIO(texto)))
    else:
        raise ErrorDeNomina("Formato no soportado: guarda el archivo como .xlsx o .csv.")
    if not filas:
        return []
    encabezados = [str(e or "").strip().lower().replace(" ", "_") for e in filas[0]]
    renglones = []
    for fila in filas[1:]:
        if fila and any(valor not in (None, "") for valor in fila):
            renglones.append(dict(zip(encabezados, fila)))
    return renglones


def a_fecha_hora(valor):
    """Excel guarda datetime; un CSV, texto como '19/10/2026 05:58:12' o '2026-10-19 05:58'."""
    if isinstance(valor, datetime):
        return valor
    texto = str(valor).strip()
    for formato in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(texto, formato)
        except ValueError:
            continue
    raise ErrorDeNomina(f"No entiendo la fecha y hora «{texto}».")


def numero_desde_codigo(codigo):
    """'RAYA-T0008' -> 'T0008'. También acepta el número solo, por si se teclea a mano."""
    texto = str(codigo).strip().upper()
    if texto.startswith(PREFIJO_GAFETE):
        texto = texto[len(PREFIJO_GAFETE):]
    return texto


def jornadas_desde_marcas(renglones, permitidos):
    """Lecturas sueltas del escáner -> [(id_empleado, entrada, salida o None)], abiertas, desconocidos."""
    marcas = defaultdict(list)
    desconocidos = set()
    for renglon in renglones:
        numero = numero_desde_codigo(renglon["codigo"])
        if numero not in permitidos:
            desconocidos.add(numero)
            continue
        marcas[permitidos[numero]].append(a_fecha_hora(renglon["fecha_hora"]))
    jornadas, abiertas = [], 0
    for id_empleado, horas in marcas.items():
        horas.sort()
        entrada = None
        ultima = None
        for hora in horas:
            if ultima is not None and hora - ultima < LECTURA_REPETIDA:
                continue                                   # el mismo gafete leído dos veces
            ultima = hora
            if entrada is None:
                entrada = hora
            elif hora - entrada > JORNADA_MAXIMA:
                jornadas.append((id_empleado, entrada, None))   # la anterior nunca se cerró
                abiertas += 1
                entrada = hora
            else:
                jornadas.append((id_empleado, entrada, hora))
                entrada = None
        if entrada is not None:
            jornadas.append((id_empleado, entrada, None))
            abiertas += 1
    return jornadas, abiertas, desconocidos


def jornadas_desde_reloj(renglones, permitidos):
    """Formato de reloj checador: un renglón por jornada con entrada y salida."""
    jornadas, abiertas, desconocidos = [], 0, set()
    for renglon in renglones:
        numero = numero_desde_codigo(renglon["numero_empleado"])
        if numero not in permitidos:
            desconocidos.add(numero)
            continue
        fecha = renglon["fecha"]
        fecha = fecha.date() if isinstance(fecha, datetime) else a_fecha_hora(f"{fecha} 00:00").date()
        entrada = datetime.combine(fecha, _a_hora(renglon["entrada"]))
        salida = None
        if renglon.get("salida") not in (None, ""):
            salida = datetime.combine(fecha, _a_hora(renglon["salida"]))
            if salida <= entrada:
                salida += timedelta(days=1)                # turno de noche: sale al día siguiente
        else:
            abiertas += 1
        jornadas.append((permitidos[numero], entrada, salida))
    return jornadas, abiertas, desconocidos


def _a_hora(valor):
    if isinstance(valor, time):
        return valor
    if isinstance(valor, datetime):
        return valor.time()
    return datetime.strptime(str(valor).strip()[:5], "%H:%M").time()


def _revisar_dia(id_empleado, dia, hora_entrada, horas_turno, descanso, ingreso, jornadas, festivos):
    """Lo que el registro dice de un día: [(tipo, cantidad, motivo)]."""
    # En PostgreSQL extract(dow): 0 = domingo; en Python weekday(): 6 = domingo
    dia_semana_pg = (dia.weekday() + 1) % 7
    if dia < ingreso or dia_semana_pg == descanso or dia in festivos:
        return []
    if not jornadas:
        return [("FALTA", Decimal(1), "Sin registro de entrada en un día laborable")]
    propuesta = []
    entrada = min(e for e, _ in jornadas)
    hora_esperada = datetime.combine(dia, hora_entrada)
    if entrada - hora_esperada > TOLERANCIA_RETARDO:
        minutos = int((entrada - hora_esperada).total_seconds() // 60)
        propuesta.append(("RETARDO", Decimal(1), f"Entró a las {entrada:%H:%M}, {minutos} min tarde"))
    trabajadas = sum(((s - e).total_seconds() / 3600 for e, s in jornadas if s is not None), 0.0)
    extra = Decimal(str(round(trabajadas, 2))) - Decimal(horas_turno)
    if extra >= MINIMO_HORA_EXTRA:
        # Se proponen horas completas y medias: la ley paga por hora y el supervisor decide
        extra = (extra * 2).to_integral_value(rounding="ROUND_FLOOR") / 2
        propuesta.append(("HORAS_EXTRA", extra, f"Trabajó {trabajadas:.2f} h; su turno es de {horas_turno} h"))
    return propuesta


def _dibujar_gafete(hoja, x, y, ancho, alto, empresa, numero, nombre, area):
    hoja.setStrokeColorRGB(0.42, 0.24, 0.15)
    hoja.setLineWidth(1)
    hoja.rect(x, y, ancho, alto)
    hoja.setFillColorRGB(0.42, 0.24, 0.15)
    hoja.rect(x, y + alto - 11 * mm, ancho, 11 * mm, stroke=0, fill=1)
    hoja.setFillColorRGB(0.88, 0.65, 0.15)
    hoja.setFont("Helvetica-Bold", 12)
    hoja.drawString(x + 4 * mm, y + alto - 7.5 * mm, empresa)
    imagen = qrcode.make(PREFIJO_GAFETE + numero, box_size=6, border=1)
    memoria = io.BytesIO()
    imagen.save(memoria, format="PNG")
    memoria.seek(0)
    lado = 34 * mm
    hoja.drawImage(ImageReader(memoria), x + ancho - lado - 3 * mm, y + 4 * mm, lado, lado)
    hoja.setFillColorRGB(0.12, 0.16, 0.22)
    hoja.setFont("Helvetica-Bold", 11)
    renglones = nombre.split()
    hoja.drawString(x + 4 * mm, y + alto - 18 * mm, " ".join(renglones[:2]))
    hoja.drawString(x + 4 * mm, y + alto - 23 * mm, " ".join(renglones[2:]))
    hoja.setFont("Helvetica", 9)
    hoja.drawString(x + 4 * mm, y + 14 * mm, area[:26])
    hoja.setFont("Helvetica-Bold", 14)
    hoja.drawString(x + 4 * mm, y + 6 * mm, numero)
