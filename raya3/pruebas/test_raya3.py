"""
Pruebas de Raya 3.0.

    python -m pytest raya3/pruebas -v

OJO: vuelven a crear la base raya3 con la demostración (crear_base.ps1 -Demo), y al final
la dejan así. Necesitan PostgreSQL encendido y psql a la mano.

Cuatro grupos:
  1. El cálculo del pago (nomina.py) con casos hechos a mano. No usa la base.
  2. Las reglas que pone la BASE: aunque alguien se salte la app, no deja guardar basura.
  3. El CRUD y la nómina desde datos.py, como los usa la pantalla.
  4. Que la base se puede volver a construir: con el archivo de cambios y con el respaldo.
"""
import shutil
import subprocess
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import psycopg
import pytest

RAYA3 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAYA3 / "app"))
import datos   # noqa: E402
import nomina  # noqa: E402

LUNES_49 = date(2026, 11, 30)       # viene PAGADA en la demostración
LUNES_50 = date(2026, 12, 7)


# -----------------------------------------------------------------------------
# Herramientas de las pruebas
# -----------------------------------------------------------------------------

def crear_base(*opciones):
    """Corre raya3/crear_base.ps1 con las opciones dadas (-Demo, -Respaldo ruta...)."""
    shell = shutil.which("pwsh") or "powershell"
    resultado = subprocess.run([shell, "-NoProfile", "-File", str(RAYA3 / "crear_base.ps1"), *opciones],
                               capture_output=True, text=True)
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr


def correr_sql(archivo):
    """Corre un .sql sobre raya3 como postgres (igual que crear_base.ps1)."""
    resultado = subprocess.run(["psql", "-U", "postgres", "-d", "raya3", "-q", "-v", "ON_ERROR_STOP=1",
                                "-f", str(archivo)], capture_output=True, text=True)
    assert resultado.returncode == 0, resultado.stderr


TABLAS = ["area", "puesto", "prestacion", "puesto_prestacion", "concepto", "empleado", "ocupacion",
          "incidencia", "descuento", "periodo", "pago", "detalle_pago"]


def foto_de_la_base():
    """Una huella (md5) de cada tabla de la nómina, con todas sus filas en orden."""
    foto = {}
    for tabla in TABLAS:
        fila = datos.consultar(f"SELECT count(*) AS n, md5(coalesce(string_agg(t::text, '|' ORDER BY t::text), '')) AS h "
                               f"FROM {tabla} t")[0]
        foto[tabla] = (fila["n"], fila["h"])
    return foto


def nuevo_empleado(**cambios):
    """Los datos de un alta válida; cada prueba cambia lo que quiere probar."""
    base = {
        "numero_empleado": "E0041", "nombres": "José María", "primer_apellido": "De la Cruz",
        "segundo_apellido": "Ramírez", "fecha_nacimiento": date(2000, 3, 15), "rfc": "CURJ000315AB1",
        "curp": "CURJ000315HPLRMSA1", "nss": "12345678901", "correo": "jose.delacruz@teocintle.example",
        "calle": "Calle 5 de Mayo", "numero_exterior": "210", "numero_interior": None,
        "colonia": "Centro", "codigo_postal": "72000", "municipio": "Puebla", "entidad": "Puebla",
        "fecha_ingreso": date(2026, 12, 9), "salario_diario": Decimal("400.00"), "sindicalizado": True,
        "forma_pago": "TRANSFERENCIA", "clabe": "012650000000000441", "id_puesto": 6,
    }
    base.update(cambios)
    return base


@pytest.fixture(scope="module", autouse=True)
def base_de_demostracion(tmp_path_factory):
    """Base nueva con la demostración, y un archivo de cambios aparte para no ensuciar el real."""
    crear_base("-Demo")
    datos.ARCHIVO_CAMBIOS = tmp_path_factory.mktemp("cambios") / "cambios_app.sql"
    yield
    crear_base("-Demo")


# =============================================================================
#  1. El cálculo del pago
# =============================================================================

EMPLEADO = {"salario_diario": Decimal("400.00"), "sindicalizado": False}
VALES = {"nombre": "Vales", "forma_calculo": "MONTO_FIJO", "valor": Decimal("150"),
         "requiere_asistencia": False, "clave_concepto": "VALES_DESPENSA"}
ASISTENCIA = {"nombre": "Asistencia", "forma_calculo": "PORCENTAJE", "valor": Decimal("10"),
              "requiere_asistencia": True, "clave_concepto": "PREMIO_ASISTENCIA"}


def renglon(pago, clave):
    return next((r for r in pago["renglones"] if r["clave"] == clave), None)


def test_semana_completa_paga_siete_dias():
    pago = nomina.calcular_pago(EMPLEADO, 0, 0, 0, [], [], 3)
    assert pago["dias_pagados"] == Decimal("7.0000")
    assert renglon(pago, "SUELDO")["importe"] == Decimal("2800.00")


def test_una_falta_se_lleva_su_parte_del_septimo_dia():
    pago = nomina.calcular_pago(EMPLEADO, 1, 0, 0, [], [], 3)
    assert pago["dias_pagados"] == Decimal("5.8333")           # 7 - 7/6
    assert renglon(pago, "SUELDO")["importe"] == Decimal("2333.32")


def test_horas_extra_nueve_dobles_y_el_resto_triples():
    pago = nomina.calcular_pago(EMPLEADO, 0, 0, 11, [], [], 3)
    assert renglon(pago, "HORAS_EXTRA_DOBLES")["importe"] == Decimal("900.00")   # 9 × 50 × 2
    assert renglon(pago, "HORAS_EXTRA_TRIPLES")["importe"] == Decimal("300.00")  # 2 × 50 × 3
    assert renglon(pago, "HORAS_EXTRA_DOBLES")["exento"] == Decimal("450.00")    # la mitad


def test_una_falta_quita_el_premio_que_pide_asistencia_pero_no_los_vales():
    pago = nomina.calcular_pago(EMPLEADO, 1, 0, 0, [VALES, ASISTENCIA], [], 3)
    assert renglon(pago, "VALES_DESPENSA")["importe"] == Decimal("150.00")
    assert renglon(pago, "PREMIO_ASISTENCIA") is None


def test_cuota_sindical_solo_a_sindicalizados():
    assert renglon(nomina.calcular_pago(EMPLEADO, 0, 0, 0, [], [], 3), "CUOTA_SINDICAL") is None
    sindicalizado = dict(EMPLEADO, sindicalizado=True)
    assert renglon(nomina.calcular_pago(sindicalizado, 0, 0, 0, [], [], 3), "CUOTA_SINDICAL")["importe"] == Decimal("28.00")


def test_un_descuento_grande_nunca_deja_el_neto_negativo():
    prestamo = {"tipo": "PRESTAMO", "monto_semanal": Decimal("99999")}
    pago = nomina.calcular_pago(EMPLEADO, 0, 0, 0, [], [prestamo], 3)
    percepciones, deducciones, neto = nomina.totales(pago)
    assert neto == Decimal("0.00")
    assert "solo alcanzó" in renglon(pago, "PRESTAMO")["explicacion"]


def test_cada_renglon_trae_su_explicacion():
    pago = nomina.calcular_pago(EMPLEADO, 0, 0, 3, [VALES], [], 3)
    assert all(r["explicacion"] for r in pago["renglones"])


# =============================================================================
#  2. Reglas de la base (aunque alguien se salte la app)
# =============================================================================

def ejecutar_como_app(sql, parametros=None):
    with datos.conectar() as conexion:
        conexion.execute(sql, parametros or {})


def test_la_incidencia_es_debil_no_se_repite_el_mismo_dia_y_tipo():
    sql = "INSERT INTO incidencia (id_empleado, fecha, tipo, cantidad) VALUES (5, '2026-12-08', 'FALTA', 1)"
    ejecutar_como_app(sql)
    with pytest.raises(psycopg.errors.UniqueViolation):
        ejecutar_como_app(sql)
    # el mismo día y tipo, pero de OTRO empleado, sí se puede
    ejecutar_como_app("INSERT INTO incidencia (id_empleado, fecha, tipo, cantidad) VALUES (6, '2026-12-08', 'FALTA', 1)")
    ejecutar_como_app("DELETE FROM incidencia WHERE fecha = '2026-12-08' AND id_empleado IN (5, 6) AND tipo = 'FALTA'")


def test_un_nombre_con_numeros_no_entra():
    with pytest.raises(psycopg.errors.CheckViolation):
        ejecutar_como_app("UPDATE empleado SET nombres = 'Juan 2' WHERE id_empleado = 1")


def test_solo_un_puesto_abierto_por_empleado():
    with pytest.raises(psycopg.errors.UniqueViolation):
        ejecutar_como_app("INSERT INTO ocupacion (id_empleado, fecha_inicio, id_puesto) VALUES (1, '2026-12-01', 2)")


def test_una_semana_pagada_ya_no_se_toca():
    with pytest.raises(psycopg.Error, match="PAGAD"):
        ejecutar_como_app("UPDATE pago SET neto = neto WHERE id_periodo = 1")
    with pytest.raises(ValueError):
        datos.generar_nomina(LUNES_49)


def test_la_app_no_puede_leer_las_contrasenas():
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        datos.consultar("SELECT hash_contrasena FROM seguridad.usuario")


def ultima_de_la_bitacora():
    return datos.consultar("SELECT id_usuario, tabla, accion, antes, despues FROM seguridad.bitacora "
                           "ORDER BY id_bitacora DESC LIMIT 1")[0]


def test_la_bitacora_dice_que_usuario_hizo_el_cambio_y_que_cambio():
    datos.escribir("prueba de bitácora", [("UPDATE area SET nombre = 'Mostrador y caja' WHERE id_area = 2", {})])
    ultima = ultima_de_la_bitacora()
    assert (ultima["id_usuario"], ultima["tabla"], ultima["accion"]) == (datos.ID_USUARIO, "area", "CAMBIO")
    assert ultima["antes"]["nombre"] == "Mostrador" and ultima["despues"]["nombre"] == "Mostrador y caja"
    datos.escribir("prueba de bitácora", [("UPDATE area SET nombre = 'Mostrador' WHERE id_area = 2", {})])


def test_un_update_que_no_cambia_nada_no_ensucia_la_bitacora():
    antes = ultima_de_la_bitacora()
    datos.escribir("prueba de bitácora", [("UPDATE area SET nombre = nombre WHERE id_area = 1", {})])
    assert ultima_de_la_bitacora() == antes


# =============================================================================
#  3. CRUD y nómina, como los usa la pantalla
# =============================================================================

def test_alta_de_empleado_abre_su_historial_de_puestos():
    id_nuevo = datos.alta_empleado(nuevo_empleado())
    e = datos.empleado(id_nuevo)
    assert e["id_puesto"] == 6 and e["en_el_puesto_desde"] == date(2026, 12, 9)
    assert any(f["numero_empleado"] == "E0041" for f in datos.buscar_empleados("De la Cruz"))


def test_filtros_de_empleados():
    produccion = datos.buscar_empleados(id_area=1)
    assert produccion and all(f["area"] == "Producción" for f in produccion)
    assert all(f["estatus"] == "ACTIVO" for f in datos.buscar_empleados(estatus="ACTIVO"))


def test_cambiar_de_puesto_no_borra_la_historia():
    e = datos.empleado(3)
    nuevo_puesto = 2 if e["id_puesto"] != 2 else 1
    datos.cambio_empleado(dict(e, id_puesto=nuevo_puesto))
    historia = datos.consultar("SELECT id_puesto, fecha_inicio, fecha_fin FROM ocupacion "
                               "WHERE id_empleado = 3 ORDER BY fecha_inicio")
    assert historia[-1]["id_puesto"] == nuevo_puesto and historia[-1]["fecha_fin"] is None
    assert historia[-2]["id_puesto"] == e["id_puesto"] and historia[-2]["fecha_fin"] == date.today() - timedelta(days=1)


def test_alta_y_cambio_de_puesto_con_sus_prestaciones():
    id_puesto = datos.guardar_puesto({"id_puesto": None, "nombre": "Decorador de pasteles", "id_area": 1,
                                      "salario_minimo": Decimal("380"), "salario_maximo": Decimal("520")}, [1, 2])
    assert datos.puesto(id_puesto)["prestaciones"] == [1, 2]
    p = datos.puesto(id_puesto)
    datos.guardar_puesto(dict(p, salario_maximo=Decimal("550")), [1])
    assert datos.puesto(id_puesto)["prestaciones"] == [1]
    assert datos.buscar_puestos("Decorador")[0]["salario_maximo"] == Decimal("550.00")


def test_tabulador_al_reves_no_entra():
    with pytest.raises(psycopg.errors.CheckViolation):
        datos.guardar_puesto({"id_puesto": None, "nombre": "Al revés", "id_area": 1,
                              "salario_minimo": Decimal("500"), "salario_maximo": Decimal("400")}, [])


def test_generar_la_nomina_de_la_semana_50():
    n = datos.generar_nomina(LUNES_50)
    periodo = datos.periodo_de(LUNES_50)
    pagos = datos.pagos_de(periodo["id_periodo"])
    assert n == len(pagos) == 41                                   # 40 + el que entró el miércoles
    nuevo = next(p for p in pagos if p["numero_empleado"] == "E0041")
    assert nuevo["dias_pagados"] == Decimal("4.6667")              # no se le pagan lunes y martes
    for p in pagos:
        assert p["neto"] == p["total_percepciones"] - p["total_deducciones"]


def test_recalcular_una_semana_calculada_no_duplica():
    datos.generar_nomina(LUNES_50)
    periodo = datos.periodo_de(LUNES_50)
    assert len(datos.pagos_de(periodo["id_periodo"])) == 41


def test_recibos_pdf_una_hoja_por_pago_con_su_neto(tmp_path):
    """El PDF de la semana trae una hoja por empleado, y cada hoja dice su neto."""
    from pypdf import PdfReader
    import recibo_pdf
    periodo = datos.periodo_de(LUNES_50)
    pagos = datos.pagos_de(periodo["id_periodo"])
    ruta = tmp_path / "semana50.pdf"
    recibo_pdf.escribir_recibos(ruta, [(datos.encabezado_del_recibo(g["id_pago"]), datos.detalle_de(g["id_pago"]))
                                       for g in pagos])
    hojas = PdfReader(ruta).pages
    assert len(hojas) == len(pagos) == 41
    primera = hojas[0].extract_text()
    assert pagos[0]["numero_empleado"] in primera
    assert recibo_pdf.dinero(pagos[0]["neto"]) in primera
    assert "TODAVÍA NO PAGADA" in primera                          # la semana 50 apenas se calculó


def test_marcar_pagada_y_dar_de_baja():
    periodo = datos.periodo_de(LUNES_50)
    datos.marcar_pagada(periodo["id_periodo"], periodo["numero"], periodo["anio"])
    assert datos.periodo_de(LUNES_50)["estado"] == "PAGADO"
    datos.baja_empleado(30, "E0030", date(2026, 12, 13))
    e = datos.empleado(30)
    assert e["estatus"] == "BAJA" and e["id_puesto"] is None      # su historial quedó cerrado


# =============================================================================
#  4. Volver a construir la base
# =============================================================================

def test_con_el_archivo_de_cambios_la_base_queda_igual(tmp_path):
    antes = foto_de_la_base()
    texto = datos.ARCHIVO_CAMBIOS.read_text(encoding="utf-8")
    assert texto.count("BEGIN;") == texto.count("COMMIT;") > 0
    crear_base("-Demo")
    correr_sql(datos.ARCHIVO_CAMBIOS)
    correr_sql(RAYA3 / "bd" / "07_ajustar_secuencias.sql")
    assert foto_de_la_base() == antes
    # y las secuencias siguen donde deben: el próximo empleado no choca con uno existente
    assert datos.siguiente_id("empleado", "id_empleado") == 42


def test_con_el_respaldo_la_base_queda_igual(tmp_path):
    antes = foto_de_la_base()
    respaldo = tmp_path / "respaldo.sql"
    datos.escribir_respaldo(respaldo)
    crear_base("-Respaldo", str(respaldo))
    assert foto_de_la_base() == antes
