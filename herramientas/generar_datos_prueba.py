"""
Genera bd/06_datos_prueba.sql: la empresa ficticia Teocintle Panadería con 40
empleados, su política de prestaciones, contratos, cuentas, créditos, una semana
de checador e incidencias, y los periodos abiertos de octubre de 2026.

    python herramientas/generar_datos_prueba.py

Todo es FICTICIO pero VÁLIDO: los RFC, CURP, NSS y CLABE se arman con las reglas
oficiales y su dígito verificador, para que la app los acepte como acepta los reales.
No hay azar: los mismos datos salen siempre (cada número sale de la posición del
empleado en la lista), así las pruebas y las capturas de pantalla son repetibles.

Nombres: listas de nombres y apellidos más frecuentes publicadas por el INEGI.
"""
import sys
import unicodedata
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "app"))
from raya.calculo import Politica, factor_de_integracion, redondear          # noqa: E402
from raya.validaciones import (digito_verificador_clabe, digito_verificador_curp,  # noqa: E402
                               digito_verificador_nss, digito_verificador_rfc)

DESTINO = RAIZ / "bd" / "06_datos_prueba.sql"
HOY = date(2026, 10, 21)

NOMBRES_H = ["SANTIAGO", "MATEO", "SEBASTIAN", "LEONARDO", "MATIAS", "EMILIANO", "DIEGO",
             "MIGUEL ANGEL", "DANIEL", "ALEXANDER"]
NOMBRES_M = ["SOFIA", "MARIA JOSE", "VALENTINA", "XIMENA", "REGINA", "CAMILA",
             "MARIA FERNANDA", "VALERIA", "RENATA", "VICTORIA"]
APELLIDOS = ["HERNANDEZ", "GARCIA", "MARTINEZ", "LOPEZ", "GONZALEZ", "PEREZ", "RODRIGUEZ",
             "SANCHEZ", "RAMIREZ", "CRUZ", "FLORES", "GOMEZ", "MORALES", "VAZQUEZ", "REYES",
             "JIMENEZ", "TORRES", "DIAZ", "GUTIERREZ", "RUIZ"]

AREAS = [  # clave, nombre
    ("ADM", "Administración"), ("PLA", "Planta de producción"), ("REP", "Reparto"),
    ("SCE", "Sucursal Centro"), ("SAN", "Sucursal Angelópolis"), ("SCH", "Sucursal Cholula"),
]
PUESTOS = [  # nombre, riesgo, mínimo, máximo, es_direccion
    ("Director general", "01", 2200, 3000, True),
    ("Gerente de administración y finanzas", "01", 1200, 1600, True),
    ("Analista de recursos humanos", "01", 450, 600, False),
    ("Analista de nóminas", "01", 450, 600, False),
    ("Auxiliar contable", "01", 400, 520, False),
    ("Gerente de planta", "02", 1100, 1500, True),
    ("Supervisor de producción", "02", 600, 750, False),
    ("Maestro panadero", "02", 520, 650, False),
    ("Panadero", "02", 380, 480, False),
    ("Ayudante de panadero", "02", 315.04, 360, False),
    ("Supervisor de reparto", "03", 560, 680, False),
    ("Chofer repartidor", "03", 420, 500, False),
    ("Gerente de sucursal", "01", 700, 900, False),
    ("Vendedor de mostrador", "01", 315.04, 400, False),
    ("Cajero", "01", 340, 420, False),
]
TURNOS = [  # nombre, c_TipoJornada, entrada, salida, horas
    ("Administrativo", "01", "09:00", "17:00", 8),
    ("Nocturno de planta", "02", "22:00", "05:00", 7),
    ("Matutino", "01", "07:00", "15:00", 8),
    ("Vespertino", "03", "14:00", "21:30", 7.5),
]
# Plantilla: (área, puesto [índice en PUESTOS + 1], turno [índice + 1], salario diario, contrato, modalidad)
PLANTILLA = [
    ("ADM", 1, 1, 2600, "01", None), ("ADM", 2, 1, 1400, "01", None), ("ADM", 3, 1, 520, "01", None),
    ("ADM", 4, 1, 520, "01", None), ("ADM", 5, 1, 470, "01", None),
    ("PLA", 6, 2, 1300, "01", None), ("PLA", 7, 2, 680, "01", None), ("PLA", 8, 2, 600, "01", None),
    ("PLA", 8, 2, 580, "01", None),
    ("PLA", 9, 2, 470, "01", None), ("PLA", 9, 2, 455, "01", None), ("PLA", 9, 2, 440, "01", None),
    ("PLA", 9, 2, 430, "01", None), ("PLA", 9, 2, 420, "01", None), ("PLA", 9, 2, 410, "01", None),
    ("PLA", 9, 2, 400, "01", None), ("PLA", 9, 2, 400, "01", None),
    ("PLA", 10, 2, 315.04, "01", None), ("PLA", 10, 2, 330, "01", None),
    ("PLA", 10, 2, 315.04, "04", None), ("PLA", 10, 2, 315.04, "04", None),
    ("REP", 11, 3, 600, "01", None),
    ("REP", 12, 3, 480, "01", None), ("REP", 12, 3, 470, "01", None), ("REP", 12, 3, 455, "01", None),
    ("REP", 12, 3, 440, "01", None), ("REP", 12, 3, 430, "01", "PRUEBA"),
    ("SCE", 13, 3, 780, "01", None), ("SCE", 14, 3, 340, "01", None), ("SCE", 14, 4, 330, "01", None),
    ("SCE", 14, 4, 315.04, "01", "PRUEBA"), ("SCE", 15, 3, 360, "01", None),
    ("SAN", 13, 3, 800, "01", None), ("SAN", 14, 3, 350, "01", None), ("SAN", 14, 4, 330, "01", None),
    ("SAN", 15, 4, 315.04, "01", "CAPACITACION_INICIAL"),
    ("SCH", 13, 3, 760, "01", None), ("SCH", 14, 3, 335, "01", None), ("SCH", 14, 4, 325, "01", None),
    ("SCH", 15, 3, 350, "01", None),
]
# Jefe inmediato de cada área (número de empleado). El jefe de área reporta al director (1).
JEFES = {"ADM": 1, "PLA": 6, "REP": 22, "SCE": 28, "SAN": 33, "SCH": 37}
BANCOS = ["012", "002", "014", "072", "021", "127"]


def sin_acentos(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def primer_nombre_util(nombre):
    """En RFC y CURP, a 'MARIA JOSE' o 'JOSE LUIS' se le toma el segundo nombre."""
    partes = nombre.split()
    if len(partes) > 1 and partes[0] in ("MARIA", "JOSE", "MA.", "J."):
        return partes[1]
    return partes[0]


def primera_vocal_interna(palabra):
    for letra in palabra[1:]:
        if letra in "AEIOU":
            return letra
    return "X"


def primera_consonante_interna(palabra):
    for letra in palabra[1:]:
        if letra not in "AEIOU":
            return letra
    return "X"


def armar_rfc(nombre, paterno, materno, nacimiento, n):
    base = paterno[0] + primera_vocal_interna(paterno) + materno[0] + primer_nombre_util(nombre)[0]
    base += nacimiento.strftime("%y%m%d")
    homoclave = "ABCDEFGHJKLMNPQRSTUVWXYZ123456789"[n % 33] + "ABCDEFGHJKLMNPQRSTUVWXYZ123456789"[(n * 7) % 33]
    return base + homoclave + digito_verificador_rfc(base + homoclave)


def armar_curp(nombre, paterno, materno, nacimiento, sexo):
    util = primer_nombre_util(nombre)
    base = paterno[0] + primera_vocal_interna(paterno) + materno[0] + util[0]
    base += nacimiento.strftime("%y%m%d") + sexo + "PL"
    base += primera_consonante_interna(paterno) + primera_consonante_interna(materno) + primera_consonante_interna(util)
    base += "0" if nacimiento.year < 2000 else "A"
    return base + digito_verificador_curp(base)


def armar_nss(n, nacimiento, ingreso):
    base = f"75{ingreso.year % 100:02d}{nacimiento.year % 100:02d}{1000 + n:04d}"
    return base + digito_verificador_nss(base)


def armar_clabe(n):
    base = BANCOS[n % len(BANCOS)] + "650" + f"{40000000000 + n * 7919:011d}"
    return base + digito_verificador_clabe(base)


def q(valor):
    """Valor como literal SQL."""
    if valor is None:
        return "NULL"
    if isinstance(valor, bool):
        return "TRUE" if valor else "FALSE"
    if isinstance(valor, (int, float, D)):
        return str(valor)
    return "'" + str(valor).replace("'", "''") + "'"


def insert(tabla, columnas, filas):
    lineas = [f"INSERT INTO {tabla} ({', '.join(columnas)}) VALUES"]
    lineas.append(",\n".join("    (" + ", ".join(q(v) for v in fila) + ")" for fila in filas) + ";\n")
    return "\n".join(lineas)


def main():
    sql = ["-- Datos de prueba de Teocintle Panadería. GENERADO por herramientas/generar_datos_prueba.py: no editar.",
           "-- Todos los datos son ficticios (RFC, CURP, NSS y CLABE válidos en formato, no registrados).",
           "\\connect nomina", "BEGIN;", ""]

    sql.append(insert("empresa", ["id_empresa", "rfc", "razon_social", "nombre_comercial", "regimen_fiscal",
                                  "registro_patronal", "clase_riesgo", "prima_riesgo", "entidad_federativa",
                                  "codigo_postal", "zona_salarial", "tasa_isn"],
                      [(1, "MHT150312QK8", "MOLINOS Y HORNOS TEOCINTLE", "Teocintle Panadería", "601",
                        "E7012345105", 2, D("2.59840"), "PUE", "72000", "GENERAL", D("3.00"))]))
    sql.append(insert("area", ["id_area", "id_empresa", "clave", "nombre"],
                      [(i + 1, 1, clave, nombre) for i, (clave, nombre) in enumerate(AREAS)]))
    sql.append(insert("puesto", ["id_puesto", "id_empresa", "nombre", "riesgo_puesto", "salario_minimo",
                                 "salario_maximo", "es_direccion"],
                      [(i + 1, 1, p[0], p[1], D(str(p[2])), D(str(p[3])), p[4]) for i, p in enumerate(PUESTOS)]))
    sql.append(insert("turno", ["id_turno", "id_empresa", "nombre", "tipo_jornada", "hora_entrada", "hora_salida",
                                "horas_diarias"],
                      [(i + 1, 1, t[0], t[1], t[2], t[3], D(str(t[4]))) for i, t in enumerate(TURNOS)]))

    # Política de prestaciones (RF-PRE-01/02): las de ley no pueden bajar del mínimo
    prestaciones = [
        (1, "AGUINALDO", "Aguinaldo", "DIAS", 20, 15, "AGUINALDO"),
        (2, "PRIMA_VACACIONAL", "Prima vacacional", "PORCENTAJE", 30, 25, "PRIMA_VACACIONAL"),
        (3, "PRIMA_DOMINICAL", "Prima dominical", "PORCENTAJE", 25, 25, "PRIMA_DOMINICAL"),
        (4, "VALES_DESPENSA", "Vales de despensa (mensual)", "MONTO", 1200, None, "VALES_DESPENSA"),
        (5, "FONDO_AHORRO", "Fondo de ahorro (empresa = trabajador)", "PORCENTAJE", 5, None, "FONDO_AHORRO_EMPRESA"),
        (6, "PREMIO_PUNTUALIDAD", "Premio de puntualidad", "PORCENTAJE", 10, None, "PREMIO_PUNTUALIDAD"),
        (7, "PREMIO_ASISTENCIA", "Premio de asistencia", "PORCENTAJE", 10, None, "PREMIO_ASISTENCIA"),
        (8, "COMISION", "Comisión sobre ventas", "PORCENTAJE", 0, None, "COMISIONES"),
        # Contrato colectivo con el sindicato de la planta: 1 % del sueldo, solo a sindicalizados
        (9, "CUOTA_SINDICAL", "Cuota sindical ordinaria", "PORCENTAJE", 1, None, "CUOTA_SINDICAL"),
    ]
    sql.append(insert("prestacion", ["id_prestacion", "id_empresa", "clave", "nombre", "unidad", "valor_empresa",
                                     "minimo_de_ley", "clave_concepto"],
                      [(p[0], 1, p[1], p[2], p[3], D(p[4]), None if p[5] is None else D(p[5]), p[6]) for p in prestaciones]))
    # Por puesto: los vendedores ganan 2 % de comisión; los puestos de dirección no tienen premios
    por_puesto = [(8, 14, D(2))]
    for puesto in (1, 2, 6):
        por_puesto += [(6, puesto, D(0)), (7, puesto, D(0))]
    sql.append(insert("prestacion_puesto", ["id_prestacion", "id_puesto", "valor"], por_puesto))

    empleados, contratos, historial, cuentas = [], [], [], []
    for n, (area, puesto, turno, salario, tipo_contrato, modalidad) in enumerate(PLANTILLA, start=1):
        sexo = "M" if n % 2 == 0 else "H"
        nombre = (NOMBRES_M if sexo == "M" else NOMBRES_H)[(n * 3) % 10]
        paterno = APELLIDOS[(n * 7) % 20]
        materno = APELLIDOS[(n * 11 + 3) % 20]
        nacimiento = date(1970 + (n * 13) % 33, 1 + (n * 5) % 12, 1 + (n * 3) % 28)
        if tipo_contrato == "04":
            ingreso = date(2026, 10, 1)
        elif modalidad == "PRUEBA":
            ingreso = date(2026, 10, 5)
        elif modalidad == "CAPACITACION_INICIAL":
            ingreso = date(2026, 9, 1)
        else:
            ingreso = date(2015 + (n * 3) % 11, 1 + (n * 7) % 12, 1 + (n * 5) % 28)
        if ingreso >= HOY:
            ingreso = date(2026, 3, 2)
        id_area = [a[0] for a in AREAS].index(area) + 1
        correo = f"{primer_nombre_util(nombre).lower()}.{paterno.lower()}{n:02d}@teocintle.example"
        empleados.append((n, 1, f"T{n:04d}", nombre, paterno, materno,
                          armar_rfc(nombre, paterno, materno, nacimiento, n),
                          armar_curp(nombre, paterno, materno, nacimiento, sexo),
                          armar_nss(n, nacimiento, ingreso), nacimiento, sexo, correo,
                          f"222{5550000 + n * 37:07d}", "72000" if n % 3 else "72810",
                          ingreso, id_area, puesto, turno, None))
        salario = D(str(salario))
        fecha_fin = date(2026, 11, 15) if tipo_contrato == "04" else None
        fin_modalidad = None
        if modalidad == "PRUEBA":
            fin_modalidad = ingreso + timedelta(days=30)
        if modalidad == "CAPACITACION_INICIAL":
            fin_modalidad = ingreso + timedelta(days=90)
        periodicidad = "04" if area == "ADM" else "02"
        # Sindicalizados: el personal operativo de planta y los choferes (puestos 8, 9, 10 y 12)
        sindicalizado = puesto in (8, 9, 10, 12)
        contratos.append((n, n, tipo_contrato, modalidad or "NINGUNA", ingreso, fecha_fin, fin_modalidad,
                          salario, periodicidad, sindicalizado))
        anios = max((HOY - ingreso).days // 365, 0)
        politica = Politica(dias_aguinaldo=D(20), prima_vacacional=D(30))
        sdi = redondear(salario * factor_de_integracion(politica, anios))
        if anios >= 2:     # los antiguos tuvieron un aumento el 1 de enero de 2026
            anterior = redondear(salario / D("1.06"))
            historial.append((n, ingreso, anterior, redondear(anterior * factor_de_integracion(politica, anios - 1)),
                              "Alta"))
            historial.append((n, date(2026, 1, 1), salario, sdi, "Aumento anual 6 %"))
        else:
            historial.append((n, ingreso, salario, sdi, "Alta"))
        titular = f"{nombre} {paterno} {materno}"
        consentimiento = datetime.combine(ingreso, datetime.min.time()) + timedelta(days=1, hours=10)
        if n % 9 == 0:
            cuentas.append((n, "EFECTIVO", None, None, titular, consentimiento,
                            "Formato FP-01 firmado en la contratación: el trabajador eligió efectivo"))
        else:
            clabe = armar_clabe(n)
            cuentas.append((n, "TRANSFERENCIA", clabe[:3], clabe, titular, consentimiento,
                            "Formato FP-01 de forma de pago firmado en la contratación (folio FP-%04d)" % n))

    sql.append(insert("empleado", ["id_empleado", "id_empresa", "numero_empleado", "nombre", "primer_apellido",
                                   "segundo_apellido", "rfc", "curp", "nss", "fecha_nacimiento", "sexo", "correo",
                                   "telefono", "codigo_postal", "fecha_ingreso", "id_area", "id_puesto", "id_turno",
                                   "id_jefe"], empleados))
    # Los jefes se asignan después: un empleado no puede apuntar a otro que aún no existe
    for n in range(1, len(PLANTILLA) + 1):
        area = PLANTILLA[n - 1][0]
        jefe = JEFES[area] if JEFES[area] != n else (1 if n != 1 else None)
        if jefe:
            sql.append(f"UPDATE empleado SET id_jefe = {jefe} WHERE id_empleado = {n};")
    sql.append("")
    sql.append(insert("contrato", ["id_contrato", "id_empleado", "tipo_contrato", "modalidad", "fecha_inicio",
                                   "fecha_fin", "fin_modalidad", "salario_diario", "periodicidad_pago", "sindicalizado"],
                      contratos))
    sql.append(insert("historial_salario", ["id_empleado", "vigente_desde", "salario_diario", "sdi", "motivo"], historial))
    sql.append(insert("cuenta_pago", ["id_empleado", "metodo", "clave_banco", "clabe", "titular",
                                      "fecha_consentimiento", "evidencia_consentimiento"], cuentas))
    sql.append(insert("prestacion_empleado", ["id_prestacion", "id_empleado", "valor", "vigente_desde"],
                      [(1, 8, D(30), date(2024, 1, 1))]))      # el maestro panadero negoció 30 días de aguinaldo
    sql.append(insert("credito", ["id_empleado", "tipo", "numero_credito", "forma_descuento", "valor", "monto_total",
                                  "saldo", "fecha_inicio"], [
        (10, "INFONAVIT", "2419876543", "PORCENTAJE", D(20), None, None, date(2023, 5, 1)),
        (23, "INFONAVIT", "2420112233", "VECES_UMA", D("18.5"), None, None, date(2024, 2, 1)),
        (12, "FONACOT", "FN-558812", "CUOTA_FIJA", D(650), None, None, date(2026, 6, 1)),
        (26, "FONACOT", "FN-559934", "CUOTA_FIJA", D(900), None, None, date(2026, 8, 1)),
        (14, "PRESTAMO_EMPRESA", "PR-2026-004", "CUOTA_FIJA", D(1000), D(4000), D(2500), date(2026, 7, 1)),
        (16, "PENSION_ALIMENTICIA", "Juzgado 3.º Familiar Puebla 1187/2025", "PORCENTAJE", D(25), None, None,
         date(2025, 11, 1)),
        (24, "DANO", "DA-2026-011", "CUOTA_FIJA", D(400), D(600), D(600), date(2026, 10, 1)),
    ]))

    # Periodos de octubre de 2026 (abiertos: los calcula la app)
    sql.append(insert("periodo", ["id_periodo", "id_empresa", "periodicidad_pago", "anio", "numero", "fecha_inicio",
                                  "fecha_fin", "fecha_pago", "dias_pago"], [
        (1, 1, "02", 2026, 42, date(2026, 10, 12), date(2026, 10, 18), date(2026, 10, 17), 7),
        (2, 1, "04", 2026, 19, date(2026, 10, 1), date(2026, 10, 15), date(2026, 10, 15), 15),
        (3, 1, "02", 2026, 43, date(2026, 10, 19), date(2026, 10, 25), date(2026, 10, 24), 7),
    ]))

    sql.append(registro_jornada_e_incidencias())
    # Los id se pusieron a mano: cada secuencia debe seguir después del último número usado
    for tabla, columna in [("empresa", "id_empresa"), ("area", "id_area"), ("puesto", "id_puesto"),
                           ("turno", "id_turno"), ("prestacion", "id_prestacion"), ("empleado", "id_empleado"),
                           ("contrato", "id_contrato"), ("periodo", "id_periodo")]:
        sql.append(f"SELECT setval(pg_get_serial_sequence('{tabla}', '{columna}'), (SELECT max({columna}) FROM {tabla}));")
    sql.append("COMMIT;")
    DESTINO.write_text("\n".join(sql), encoding="utf-8")
    print(f"{len(PLANTILLA)} empleados -> {DESTINO.name}")


def registro_jornada_e_incidencias():
    """
    Semana 42 (12 al 18 de octubre de 2026) para los trabajadores de pago semanal:
    lunes a sábado según su turno, con retardos, horas extra y una falta, que son
    justo las incidencias que el supervisor captura y RH aprueba.
    """
    registros, incidencias = [], []
    lunes = date(2026, 10, 12)
    entrada_turno = {1: (9, 0, 8), 2: (22, 0, 7), 3: (7, 0, 8), 4: (14, 0, 7.5)}
    supervisor_de_area = {"PLA": 5, "REP": 6, "SCE": 7, "SAN": 8, "SCH": 9}     # id de usuario en nomina_acceso
    rh = 3
    faltas = {17: 2}                 # empleado -> día (0 = lunes)
    retardos = {11: [0, 3], 30: [1]}
    horas_extra = {9: [(1, 3), (4, 3)], 25: [(0, 3), (1, 3), (2, 3), (3, 2)]}
    for n, (area, _puesto, turno, *_resto) in enumerate(PLANTILLA, start=1):
        if area == "ADM":
            continue
        hora, minuto, horas = entrada_turno[turno]
        for dia in range(6):
            fecha = lunes + timedelta(days=dia)
            if faltas.get(n) == dia:
                continue
            if n == 19 and dia in (3, 4):          # incapacidad
                continue
            if n == 33 and dia in (2, 3, 4):       # vacaciones
                continue
            if n == 36 and dia == 5:               # permiso sin goce
                continue
            entrada = datetime.combine(fecha, datetime.min.time()) + timedelta(hours=hora, minutes=minuto)
            if dia in retardos.get(n, []):
                entrada += timedelta(minutes=18)
            extra = dict(horas_extra.get(n, [])).get(dia, 0)
            salida = entrada + timedelta(hours=horas + extra)
            registros.append((n, fecha, entrada, salida, "CHECADOR"))
        if area in ("SCE", "SAN", "SCH") and n in (29, 30, 38):     # domingo de temporada alta
            domingo = lunes + timedelta(days=6)
            entrada = datetime.combine(domingo, datetime.min.time()) + timedelta(hours=8)
            registros.append((n, domingo, entrada, entrada + timedelta(hours=7), "CHECADOR"))

    def capturar(n, tipo, fecha, cantidad, **extra):
        area = PLANTILLA[n - 1][0]
        incidencias.append((n, tipo, fecha, D(str(cantidad)), extra.get("monto"), extra.get("folio"),
                            extra.get("tipo_incapacidad"), extra.get("descripcion"), "APROBADA",
                            supervisor_de_area[area], rh))

    capturar(17, "FALTA", lunes + timedelta(days=2), 1, descripcion="No se presentó ni avisó")
    capturar(11, "RETARDO", lunes, 2, descripcion="18 minutos lunes y jueves")
    capturar(30, "RETARDO", lunes + timedelta(days=1), 1, descripcion="18 minutos martes")
    capturar(9, "HORAS_EXTRA", lunes + timedelta(days=4), 6, descripcion="Producción de pan de muerto")
    capturar(25, "HORAS_EXTRA", lunes + timedelta(days=3), 11, descripcion="Rutas extra de temporada")
    capturar(19, "INCAPACIDAD", lunes + timedelta(days=3), 2, folio="AB123456", tipo_incapacidad="02",
             descripcion="Enfermedad general, 2 días")
    capturar(33, "VACACIONES", lunes + timedelta(days=2), 3, descripcion="Vacaciones programadas")
    capturar(36, "PERMISO_SIN_GOCE", lunes + timedelta(days=5), 1, descripcion="Trámite personal")
    for n in (29, 30, 38):
        capturar(n, "DOMINGO_TRABAJADO", lunes + timedelta(days=6), 1, descripcion="Temporada de pan de muerto")
    for n, ventas in ((29, 18500), (30, 16200), (31, 9800), (34, 21300), (35, 15100), (38, 17750), (39, 12400)):
        capturar(n, "COMISION_VENTA", lunes + timedelta(days=6), 1, monto=D(ventas),
                 descripcion="Ventas de la semana según corte de caja")
    capturar(24, "DANO", lunes + timedelta(days=1), 1, monto=D(600),
             descripcion="Espejo lateral de la camioneta 3; el trabajador firmó convenio de pago en 2 partes")

    texto = insert("registro_jornada", ["id_empleado", "fecha", "entrada", "salida", "origen"], registros)
    texto += insert("incidencia", ["id_empleado", "clave_tipo", "fecha", "cantidad", "monto", "folio_imss",
                                   "tipo_incapacidad", "descripcion", "estado", "capturada_por", "revisada_por"],
                    incidencias)
    texto += insert("area_supervisor", ["id_area", "id_usuario"],
                    [(2, 5), (3, 6), (4, 7), (5, 8), (6, 9)])
    return texto


if __name__ == "__main__":
    main()
