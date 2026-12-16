"""
Todo lo que Raya 3.0 lee y escribe en la base `raya3`. Cada operación tiene su SQL
escrito completo, a la vista: aquí está "el INSERT de empleado", "el UPDATE de puesto".

Dos reglas que valen para TODA escritura (función escribir):
  1. Va en una TRANSACCIÓN: si algo falla a la mitad, se deshace todo y la base queda
     como estaba. Nunca queda una semana "a medio calcular".
  2. Cada sentencia que se hizo se AGREGA, con sus valores ya puestos, al archivo
     raya3/bd/cambios_app.sql. Si la base se borra, se vuelve a crear con
     crear_base.ps1 -Demo -Cambios y queda igual que antes de borrarse.

La conexión se puede cambiar sin tocar código, con variables de entorno:
    RAYA3_SERVIDOR, RAYA3_PUERTO, RAYA3_BASE, RAYA3_USUARIO_BD, RAYA3_CONTRASENA
    RAYA3_ID_USUARIO   el usuario de seguridad.usuario a nombre de quien queda la bitácora
"""
import os
from datetime import date, datetime, timedelta
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

import nomina

CONEXION = {
    "host": os.environ.get("RAYA3_SERVIDOR", "localhost"),
    "port": int(os.environ.get("RAYA3_PUERTO", "5432")),
    "dbname": os.environ.get("RAYA3_BASE", "raya3"),
    "user": os.environ.get("RAYA3_USUARIO_BD", "raya_app"),
    "password": os.environ.get("RAYA3_CONTRASENA", "raya_app_2026"),
}
# La app simple no tiene pantalla de entrada: trabaja a nombre de este usuario (2 = RH).
ID_USUARIO = int(os.environ.get("RAYA3_ID_USUARIO", "2"))

CARPETA_BD = Path(__file__).resolve().parents[1] / "bd"
ARCHIVO_CAMBIOS = Path(os.environ.get("RAYA3_ARCHIVO_CAMBIOS", CARPETA_BD / "cambios_app.sql"))


# =============================================================================
#  Conexión: leer y escribir
# =============================================================================

def conectar():
    """
    ClientCursor: los valores se pegan al SQL del lado de Python (con su escape correcto).
    Lo usamos porque así podemos pedir el texto EXACTO que se ejecutó (mogrify) y
    guardarlo en cambios_app.sql. dict_row: cada fila llega como diccionario.
    """
    return psycopg.connect(**CONEXION, row_factory=dict_row, cursor_factory=psycopg.ClientCursor)


def consultar(sql, parametros=None):
    """Una consulta SELECT. Regresa una lista de diccionarios (vacía si no hay filas)."""
    with conectar() as conexion:
        return conexion.execute(sql, parametros or {}).fetchall()


def siguiente_id(tabla, columna):
    """
    Pide a la secuencia el id que tendrá el próximo registro, ANTES de insertarlo.
    Por qué: el INSERT se guarda en cambios_app.sql con su id escrito. Si se dejara que
    la base lo pusiera sola, al volver a correr el archivo podrían salir otros números
    (un alta que falló también gasta un número) y las llaves foráneas quedarían mal.
    """
    fila = consultar("SELECT nextval(pg_get_serial_sequence(%(tabla)s, %(columna)s)) AS id",
                     {"tabla": tabla, "columna": columna})
    return fila[0]["id"]


def escribir(descripcion, sentencias):
    """
    Ejecuta varias sentencias (lista de parejas (sql, parámetros)) en UNA transacción y,
    si todo salió bien, las agrega a cambios_app.sql bajo un comentario con la fecha, el
    usuario y la descripción. Si algo falla, la base no cambia y el archivo tampoco.
    """
    ejecutadas = []
    with conectar() as conexion:
        with conexion.transaction():
            with conexion.cursor() as cursor:
                # para la bitácora: los triggers leen quién es el usuario de la app
                cursor.execute("SELECT set_config('raya.id_usuario', %(id)s, true)", {"id": str(ID_USUARIO)})
                for sql, parametros in sentencias:
                    cursor.execute(sql, parametros)
                    ejecutadas.append(cursor.mogrify(sql, parametros))
    _anotar_cambios(descripcion, ejecutadas)


def _anotar_cambios(descripcion, ejecutadas):
    nuevo = not ARCHIVO_CAMBIOS.exists()
    with open(ARCHIVO_CAMBIOS, "a", encoding="utf-8") as archivo:
        if nuevo:
            archivo.write(
                "-- =============================================================================\n"
                "--  cambios_app.sql · Raya 3.0 · TODO lo que se ha hecho desde la aplicación\n"
                "--  Lo escribe la app sola, en orden. Para volver a dejar la base como estaba:\n"
                "--      .\\raya3\\crear_base.ps1 -Demo -Cambios\n"
                "--  (crea la base con la demostración, corre este archivo y ajusta las secuencias)\n"
                "-- =============================================================================\n")
        # cada operación de la app es un bloque BEGIN...COMMIT, como se hizo, y con el mismo
        # usuario, para que al volver a correrlo la bitácora diga quién fue
        archivo.write(f"\n-- {datetime.now():%Y-%m-%d %H:%M:%S} · usuario {ID_USUARIO} · {descripcion}\n")
        archivo.write(f"BEGIN;\nSELECT set_config('raya.id_usuario', '{ID_USUARIO}', true);\n")
        for sentencia in ejecutadas:
            archivo.write(sentencia.strip() + ";\n")
        archivo.write("COMMIT;\n")


def mensaje_de_error(error):
    """El texto que ve el usuario cuando la base rechaza algo (un CHECK, un UNIQUE, un trigger)."""
    diagnostico = getattr(error, "diag", None)
    if isinstance(error, psycopg.errors.UniqueViolation):
        return "Ya existe un registro con ese dato: " + (diagnostico.message_detail or "")
    if isinstance(error, psycopg.errors.CheckViolation):
        return f"La base rechazó el dato (regla {diagnostico.constraint_name})."
    if isinstance(error, psycopg.errors.InvalidDatetimeFormat):
        return "Una fecha no es válida: escríbala como AAAA-MM-DD."
    if isinstance(error, psycopg.errors.InvalidTextRepresentation):
        return "Un número o una fecha no se pudo leer. Revise los campos."
    if diagnostico is not None and diagnostico.message_primary:
        return diagnostico.message_primary
    return str(error).splitlines()[0]


# =============================================================================
#  Catálogos para las listas de las pantallas
# =============================================================================

def areas():
    return consultar("SELECT id_area, nombre FROM area ORDER BY nombre")


def puestos():
    return consultar("""
        SELECT p.id_puesto, p.nombre, a.nombre AS area
          FROM puesto p JOIN area a ON a.id_area = p.id_area
         ORDER BY p.nombre""")


def prestaciones():
    return consultar("SELECT id_prestacion, nombre, forma_calculo, valor FROM prestacion ORDER BY nombre")


# =============================================================================
#  EMPLEADOS (tabla 1 del CRUD)
# =============================================================================

def buscar_empleados(texto="", id_area=None, id_puesto=None, estatus="TODOS"):
    """
    La lista de la pantalla, con sus filtros. Cada filtro vacío "no filtra":
    (%(texto)s = '' OR ...) es verdadero para todos cuando no se escribió nada.
    El puesto que se muestra es el ÚLTIMO de su historial (para una baja, el que tenía).
    """
    return consultar("""
        SELECT e.id_empleado, e.numero_empleado,
               concat_ws(' ', e.nombres, e.primer_apellido, e.segundo_apellido) AS nombre_completo,
               a.nombre AS area, p.nombre AS puesto, e.salario_diario, e.estatus
          FROM empleado e
          LEFT JOIN LATERAL (SELECT o.id_puesto FROM ocupacion o
                              WHERE o.id_empleado = e.id_empleado
                              ORDER BY o.fecha_inicio DESC LIMIT 1) ultimo ON TRUE
          LEFT JOIN puesto p ON p.id_puesto = ultimo.id_puesto
          LEFT JOIN area a   ON a.id_area = p.id_area
         WHERE (%(texto)s = ''
                OR e.numero_empleado ILIKE %(patron)s
                OR concat_ws(' ', e.nombres, e.primer_apellido, e.segundo_apellido) ILIKE %(patron)s)
           AND (%(id_area)s::INTEGER IS NULL OR a.id_area = %(id_area)s)
           AND (%(id_puesto)s::INTEGER IS NULL OR p.id_puesto = %(id_puesto)s)
           AND (%(estatus)s = 'TODOS' OR e.estatus = %(estatus)s)
         ORDER BY e.numero_empleado""",
        {"texto": texto, "patron": f"%{texto}%", "id_area": id_area, "id_puesto": id_puesto, "estatus": estatus})


def empleado(id_empleado):
    """Todos los datos de un empleado más su puesto actual (para llenar el formulario)."""
    filas = consultar("""
        SELECT e.*, o.id_puesto, o.fecha_inicio AS en_el_puesto_desde
          FROM empleado e
          LEFT JOIN ocupacion o ON o.id_empleado = e.id_empleado AND o.fecha_fin IS NULL
         WHERE e.id_empleado = %(id)s""", {"id": id_empleado})
    return filas[0] if filas else None


INSERTAR_EMPLEADO = """
    INSERT INTO empleado (id_empleado, numero_empleado, nombres, primer_apellido, segundo_apellido,
                          fecha_nacimiento, rfc, curp, nss, correo, calle, numero_exterior,
                          numero_interior, colonia, codigo_postal, municipio, entidad, fecha_ingreso,
                          salario_diario, sindicalizado, forma_pago, clabe)
    VALUES (%(id_empleado)s, %(numero_empleado)s, %(nombres)s, %(primer_apellido)s, %(segundo_apellido)s,
            %(fecha_nacimiento)s, %(rfc)s, %(curp)s, %(nss)s, %(correo)s, %(calle)s, %(numero_exterior)s,
            %(numero_interior)s, %(colonia)s, %(codigo_postal)s, %(municipio)s, %(entidad)s, %(fecha_ingreso)s,
            %(salario_diario)s, %(sindicalizado)s, %(forma_pago)s, %(clabe)s)"""

CAMBIAR_EMPLEADO = """
    UPDATE empleado
       SET numero_empleado = %(numero_empleado)s, nombres = %(nombres)s,
           primer_apellido = %(primer_apellido)s, segundo_apellido = %(segundo_apellido)s,
           fecha_nacimiento = %(fecha_nacimiento)s, rfc = %(rfc)s, curp = %(curp)s, nss = %(nss)s,
           correo = %(correo)s, calle = %(calle)s, numero_exterior = %(numero_exterior)s,
           numero_interior = %(numero_interior)s, colonia = %(colonia)s, codigo_postal = %(codigo_postal)s,
           municipio = %(municipio)s, entidad = %(entidad)s, fecha_ingreso = %(fecha_ingreso)s,
           salario_diario = %(salario_diario)s, sindicalizado = %(sindicalizado)s,
           forma_pago = %(forma_pago)s, clabe = %(clabe)s
     WHERE id_empleado = %(id_empleado)s"""

ABRIR_OCUPACION = """
    INSERT INTO ocupacion (id_empleado, fecha_inicio, fecha_fin, id_puesto)
    VALUES (%(id_empleado)s, %(fecha_inicio)s, NULL, %(id_puesto)s)"""

CERRAR_OCUPACION = """
    UPDATE ocupacion SET fecha_fin = %(fecha_fin)s
     WHERE id_empleado = %(id_empleado)s AND fecha_fin IS NULL"""


def alta_empleado(datos):
    """
    Da de alta un empleado y abre su historial de puestos desde su fecha de ingreso.
    datos: diccionario con las columnas del formulario (las mismas de INSERTAR_EMPLEADO)
    más id_puesto. Regresa el id nuevo.
    """
    datos = dict(datos, id_empleado=siguiente_id("empleado", "id_empleado"))
    escribir(f"Alta del empleado {datos['numero_empleado']}", [
        (INSERTAR_EMPLEADO, datos),
        (ABRIR_OCUPACION, {"id_empleado": datos["id_empleado"], "fecha_inicio": datos["fecha_ingreso"],
                           "id_puesto": datos["id_puesto"]}),
    ])
    return datos["id_empleado"]


def cambio_empleado(datos):
    """
    Guarda los cambios de un empleado. Si le cambiaron el PUESTO, no se sobrescribe: se
    cierra el renglón actual de su historial (hasta ayer) y se abre uno nuevo desde hoy.
    Así queda la respuesta a "¿qué puesto tenía en tal fecha?".
    """
    antes = empleado(datos["id_empleado"])
    sentencias = [(CAMBIAR_EMPLEADO, datos)]
    if antes["id_puesto"] != datos["id_puesto"]:
        hoy = date.today()
        if antes["en_el_puesto_desde"] == hoy:
            # empezó hoy en el puesto anterior: no hay historia que guardar, se corrige el renglón
            sentencias.append(("UPDATE ocupacion SET id_puesto = %(id_puesto)s "
                               "WHERE id_empleado = %(id_empleado)s AND fecha_fin IS NULL",
                               {"id_puesto": datos["id_puesto"], "id_empleado": datos["id_empleado"]}))
        else:
            sentencias.append((CERRAR_OCUPACION, {"id_empleado": datos["id_empleado"],
                                                  "fecha_fin": hoy - timedelta(days=1)}))
            sentencias.append((ABRIR_OCUPACION, {"id_empleado": datos["id_empleado"], "fecha_inicio": hoy,
                                                 "id_puesto": datos["id_puesto"]}))
    escribir(f"Cambio del empleado {datos['numero_empleado']}", sentencias)


def baja_empleado(id_empleado, numero_empleado, fecha_baja):
    """Baja lógica: el empleado nunca se borra (su historial de pagos es evidencia legal)."""
    escribir(f"Baja del empleado {numero_empleado}", [
        ("UPDATE empleado SET estatus = 'BAJA', fecha_baja = %(fecha)s WHERE id_empleado = %(id)s",
         {"fecha": fecha_baja, "id": id_empleado}),
        (CERRAR_OCUPACION, {"id_empleado": id_empleado, "fecha_fin": fecha_baja}),
    ])


# =============================================================================
#  PUESTOS (tabla 2 del CRUD)
# =============================================================================

def buscar_puestos(texto="", id_area=None):
    """Puestos con su área, cuántos empleados lo ocupan HOY y qué prestaciones otorga."""
    return consultar("""
        SELECT p.id_puesto, p.nombre, a.nombre AS area, p.salario_minimo, p.salario_maximo,
               (SELECT count(*) FROM ocupacion o
                 WHERE o.id_puesto = p.id_puesto AND o.fecha_fin IS NULL) AS empleados,
               coalesce((SELECT string_agg(pr.nombre, ', ' ORDER BY pr.nombre)
                           FROM puesto_prestacion pp JOIN prestacion pr ON pr.id_prestacion = pp.id_prestacion
                          WHERE pp.id_puesto = p.id_puesto), '') AS prestaciones
          FROM puesto p JOIN area a ON a.id_area = p.id_area
         WHERE (%(texto)s = '' OR p.nombre ILIKE %(patron)s)
           AND (%(id_area)s::INTEGER IS NULL OR p.id_area = %(id_area)s)
         ORDER BY a.nombre, p.nombre""",
        {"texto": texto, "patron": f"%{texto}%", "id_area": id_area})


def puesto(id_puesto):
    """Un puesto con la lista de ids de las prestaciones que otorga."""
    fila = consultar("SELECT * FROM puesto WHERE id_puesto = %(id)s", {"id": id_puesto})[0]
    fila["prestaciones"] = [f["id_prestacion"] for f in consultar(
        "SELECT id_prestacion FROM puesto_prestacion WHERE id_puesto = %(id)s", {"id": id_puesto})]
    return fila


def guardar_puesto(datos, ids_prestaciones):
    """
    Alta (si datos["id_puesto"] es None) o cambio de un puesto, y sus prestaciones.
    Las prestaciones se guardan "borrando y volviendo a poner" los renglones de
    puesto_prestacion: es una tabla de puras llaves, no pierde nada.
    """
    sentencias = []
    if datos["id_puesto"] is None:
        datos = dict(datos, id_puesto=siguiente_id("puesto", "id_puesto"))
        descripcion = f"Alta del puesto {datos['nombre']}"
        sentencias.append(("""
            INSERT INTO puesto (id_puesto, nombre, salario_minimo, salario_maximo, id_area)
            VALUES (%(id_puesto)s, %(nombre)s, %(salario_minimo)s, %(salario_maximo)s, %(id_area)s)""", datos))
    else:
        descripcion = f"Cambio del puesto {datos['nombre']}"
        sentencias.append(("""
            UPDATE puesto SET nombre = %(nombre)s, salario_minimo = %(salario_minimo)s,
                              salario_maximo = %(salario_maximo)s, id_area = %(id_area)s
             WHERE id_puesto = %(id_puesto)s""", datos))
        sentencias.append(("DELETE FROM puesto_prestacion WHERE id_puesto = %(id_puesto)s", datos))
    for id_prestacion in ids_prestaciones:
        sentencias.append(("INSERT INTO puesto_prestacion (id_puesto, id_prestacion) VALUES (%(p)s, %(r)s)",
                           {"p": datos["id_puesto"], "r": id_prestacion}))
    escribir(descripcion, sentencias)
    return datos["id_puesto"]


# =============================================================================
#  NÓMINA: generar la semana (la funcionalidad del sistema)
# =============================================================================

def periodos():
    return consultar("SELECT * FROM periodo ORDER BY fecha_inicio DESC")


def periodo_de(lunes):
    filas = consultar("SELECT * FROM periodo WHERE fecha_inicio = %(lunes)s", {"lunes": lunes})
    return filas[0] if filas else None


def generar_nomina(lunes):
    """
    Calcula y guarda el pago de cada empleado para la semana que empieza en `lunes`.
    Si la semana ya estaba CALCULADA, se borra lo anterior y se vuelve a calcular (por
    ejemplo, porque se capturó una falta tarde). Si ya está PAGADA, la base no deja
    (trigger tg_semana_pagada). Regresa cuántos pagos se generaron.
    """
    domingo = lunes + timedelta(days=6)
    rango = {"lunes": lunes, "domingo": domingo}
    existente = periodo_de(lunes)
    if existente and existente["estado"] == "PAGADO":
        raise ValueError("Esa semana ya está PAGADA: ya no se puede recalcular.")

    sentencias = []
    if existente:
        id_periodo = existente["id_periodo"]
        sentencias.append(("DELETE FROM detalle_pago WHERE id_pago IN "
                           "(SELECT id_pago FROM pago WHERE id_periodo = %(id)s)", {"id": id_periodo}))
        sentencias.append(("DELETE FROM pago WHERE id_periodo = %(id)s", {"id": id_periodo}))
    else:
        id_periodo = siguiente_id("periodo", "id_periodo")
        anio, semana, _ = lunes.isocalendar()
        sentencias.append(("""
            INSERT INTO periodo (id_periodo, anio, numero, fecha_inicio, fecha_fin, fecha_pago, estado)
            VALUES (%(id)s, %(anio)s, %(numero)s, %(lunes)s, %(domingo)s, %(pago)s, 'CALCULADO')""",
            {"id": id_periodo, "anio": anio, "numero": semana, "lunes": lunes, "domingo": domingo,
             "pago": domingo}))

    # Quiénes trabajaron esa semana y en qué puesto estaban (el de su historial en esas fechas)
    empleados = consultar("""
        SELECT e.id_empleado, e.numero_empleado, e.salario_diario, e.sindicalizado, e.fecha_ingreso, o.id_puesto
          FROM empleado e
          JOIN LATERAL (SELECT id_puesto FROM ocupacion
                         WHERE id_empleado = e.id_empleado AND fecha_inicio <= %(domingo)s
                           AND (fecha_fin IS NULL OR fecha_fin >= %(lunes)s)
                         ORDER BY fecha_inicio DESC LIMIT 1) o ON TRUE
         WHERE e.fecha_ingreso <= %(domingo)s AND (e.fecha_baja IS NULL OR e.fecha_baja >= %(lunes)s)
         ORDER BY e.numero_empleado""", rango)

    incidencias = {f["id_empleado"]: f for f in consultar("""
        SELECT id_empleado,
               coalesce(sum(cantidad) FILTER (WHERE tipo = 'FALTA'), 0)       AS faltas,
               coalesce(sum(cantidad) FILTER (WHERE tipo = 'INCAPACIDAD'), 0) AS incapacidades,
               coalesce(sum(cantidad) FILTER (WHERE tipo = 'HORAS_EXTRA'), 0) AS horas_extra
          FROM incidencia WHERE fecha BETWEEN %(lunes)s AND %(domingo)s
         GROUP BY id_empleado""", rango)}

    prestaciones_por_puesto = {}
    for f in consultar("""
        SELECT pp.id_puesto, pr.nombre, pr.forma_calculo, pr.valor, pr.requiere_asistencia, pr.clave_concepto
          FROM puesto_prestacion pp JOIN prestacion pr ON pr.id_prestacion = pp.id_prestacion
         ORDER BY pr.nombre"""):
        prestaciones_por_puesto.setdefault(f["id_puesto"], []).append(f)

    descuentos_por_empleado = {}
    for f in consultar("""
        SELECT id_empleado, tipo, monto_semanal FROM descuento
         WHERE fecha_inicio <= %(domingo)s AND (fecha_fin IS NULL OR fecha_fin >= %(lunes)s)
         ORDER BY id_descuento""", rango):
        descuentos_por_empleado.setdefault(f["id_empleado"], []).append(f)

    for e in empleados:
        semana = incidencias.get(e["id_empleado"], {})
        antiguedad = (domingo - e["fecha_ingreso"]).days // 365
        # Si entró a media semana, los días hábiles antes de su ingreso no se pagan
        sin_contrato = sum(1 for d in range(6) if lunes + timedelta(days=d) < e["fecha_ingreso"])
        pago = nomina.calcular_pago(
            e, semana.get("faltas", 0), semana.get("incapacidades", 0) + sin_contrato,
            semana.get("horas_extra", 0), prestaciones_por_puesto.get(e["id_puesto"], []),
            descuentos_por_empleado.get(e["id_empleado"], []), antiguedad)
        percepciones, deducciones, neto = nomina.totales(pago)

        id_pago = siguiente_id("pago", "id_pago")
        sentencias.append(("""
            INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc,
                              total_percepciones, total_deducciones, neto)
            VALUES (%(id_pago)s, %(id_periodo)s, %(id_empleado)s, %(dias)s, %(salario)s, %(sbc)s,
                    %(percepciones)s, %(deducciones)s, %(neto)s)""",
            {"id_pago": id_pago, "id_periodo": id_periodo, "id_empleado": e["id_empleado"],
             "dias": pago["dias_pagados"], "salario": pago["salario_diario"], "sbc": pago["sbc"],
             "percepciones": percepciones, "deducciones": deducciones, "neto": neto}))
        for r in pago["renglones"]:
            sentencias.append(("""
                INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion)
                VALUES (%(id_pago)s, %(clave)s, %(importe)s, %(exento)s, %(explicacion)s)""",
                dict(r, id_pago=id_pago)))

    anio, semana, _ = lunes.isocalendar()
    escribir(f"Nómina de la semana {semana} de {anio} ({len(empleados)} pagos)", sentencias)
    return len(empleados)


def marcar_pagada(id_periodo, numero, anio):
    escribir(f"Semana {numero} de {anio} marcada como PAGADA", [
        ("UPDATE periodo SET estado = 'PAGADO' WHERE id_periodo = %(id)s", {"id": id_periodo})])


def pagos_de(id_periodo):
    return consultar("""
        SELECT g.id_pago, e.numero_empleado,
               concat_ws(' ', e.nombres, e.primer_apellido, e.segundo_apellido) AS nombre_completo,
               pu.nombre AS puesto, g.dias_pagados, g.total_percepciones, g.total_deducciones, g.neto
          FROM pago g
          JOIN empleado e ON e.id_empleado = g.id_empleado
          JOIN periodo pe ON pe.id_periodo = g.id_periodo
          LEFT JOIN LATERAL (SELECT id_puesto FROM ocupacion
                              WHERE id_empleado = e.id_empleado AND fecha_inicio <= pe.fecha_fin
                              ORDER BY fecha_inicio DESC LIMIT 1) o ON TRUE
          LEFT JOIN puesto pu ON pu.id_puesto = o.id_puesto
         WHERE g.id_periodo = %(id)s
         ORDER BY e.numero_empleado""", {"id": id_periodo})


def detalle_de(id_pago):
    return consultar("""
        SELECT c.tipo, c.nombre, d.importe, d.importe_exento, d.explicacion
          FROM detalle_pago d JOIN concepto c ON c.clave = d.clave_concepto
         WHERE d.id_pago = %(id)s
         ORDER BY c.tipo DESC, d.importe DESC""", {"id": id_pago})


def encabezado_del_recibo(id_pago):
    """
    Todo lo que lleva arriba el recibo PDF: quién es, qué puesto y área tenía ESA semana
    (del historial, no el de hoy), la semana y los totales.
    """
    return consultar("""
        SELECT g.id_pago, e.numero_empleado,
               concat_ws(' ', e.nombres, e.primer_apellido, e.segundo_apellido) AS nombre_completo,
               e.rfc, e.curp, e.nss, e.forma_pago, e.clabe,
               pu.nombre AS puesto, a.nombre AS area,
               pe.anio, pe.numero, pe.fecha_inicio, pe.fecha_fin, pe.fecha_pago, pe.estado,
               g.dias_pagados, g.salario_diario, g.sbc,
               g.total_percepciones, g.total_deducciones, g.neto
          FROM pago g
          JOIN empleado e ON e.id_empleado = g.id_empleado
          JOIN periodo pe ON pe.id_periodo = g.id_periodo
          LEFT JOIN LATERAL (SELECT id_puesto FROM ocupacion
                              WHERE id_empleado = e.id_empleado AND fecha_inicio <= pe.fecha_fin
                              ORDER BY fecha_inicio DESC LIMIT 1) o ON TRUE
          LEFT JOIN puesto pu ON pu.id_puesto = o.id_puesto
          LEFT JOIN area a ON a.id_area = pu.id_area
         WHERE g.id_pago = %(id)s""", {"id": id_pago})[0]


# =============================================================================
#  RESPALDO: toda la información de la empresa como INSERTs
# =============================================================================

# En orden: primero las tablas de las que dependen otras. concepto no va porque
# ya lo pone 04_catalogos.sql; la parte de seguridad tampoco (los hashes de las
# contraseñas no se pueden leer desde la app, a propósito).
TABLAS_DEL_RESPALDO = [
    ("area", "id_area"), ("puesto", "id_puesto"), ("prestacion", "id_prestacion"),
    ("puesto_prestacion", "id_puesto, id_prestacion"), ("empleado", "id_empleado"),
    ("ocupacion", "id_empleado, fecha_inicio"), ("incidencia", "id_empleado, fecha, tipo"),
    ("descuento", "id_descuento"), ("periodo", "id_periodo"), ("pago", "id_pago"),
    ("detalle_pago", "id_pago, clave_concepto"),
]


def escribir_respaldo(ruta):
    """
    Escribe en `ruta` un .sql con un INSERT por cada fila de cada tabla. Se carga sobre
    una base recién creada con 01 a 04 (sin la demostración) y después 07.
    Los nombres de tabla y columna vienen de la lista de arriba (escrita aquí, no de la
    pantalla), por eso es seguro pegarlos al SQL.
    """
    with conectar() as conexion, open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(f"-- Respaldo de raya3 · {datetime.now():%Y-%m-%d %H:%M:%S}\n"
                      "-- Cargar sobre una base nueva: crear_base.ps1 (sin -Demo), este archivo y 07.\n"
                      "-- El empleado se inserta sin jefe y el jefe se pone al final (puede apuntar a uno posterior).\n"
                      "-- Las semanas PAGADAS entran como CALCULADAS y se marcan al final: si no, el trigger\n"
                      "-- tg_semana_pagada no dejaría meter sus pagos.\n\n")
        jefes = []
        pagadas = []
        for tabla, orden in TABLAS_DEL_RESPALDO:
            cursor = conexion.execute(f"SELECT * FROM {tabla} ORDER BY {orden}")
            columnas = [c.name for c in cursor.description]
            filas = cursor.fetchall()
            archivo.write(f"-- {tabla}: {len(filas)} filas\n")
            for fila in filas:
                if tabla == "empleado" and fila["id_jefe"] is not None:
                    jefes.append((fila["id_empleado"], fila["id_jefe"]))
                    fila = dict(fila, id_jefe=None)
                if tabla == "periodo" and fila["estado"] == "PAGADO":
                    pagadas.append(fila["id_periodo"])
                    fila = dict(fila, estado="CALCULADO")
                marcas = ", ".join(f"%({c})s" for c in columnas)
                sql = f"INSERT INTO {tabla} ({', '.join(columnas)}) VALUES ({marcas})"
                archivo.write(cursor.mogrify(sql, fila) + ";\n")
            archivo.write("\n")
        for id_empleado, id_jefe in jefes:
            archivo.write(f"UPDATE empleado SET id_jefe = {int(id_jefe)} WHERE id_empleado = {int(id_empleado)};\n")
        for id_periodo in pagadas:
            archivo.write(f"UPDATE periodo SET estado = 'PAGADO' WHERE id_periodo = {int(id_periodo)};\n")
