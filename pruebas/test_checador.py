"""
Checador con escáner QR (entrevista, pregunta 9): de lecturas sueltas a jornadas, y de
jornadas a propuestas de incidencia. Son funciones puras: no necesitan la base.
"""
from datetime import date, datetime, time
from decimal import Decimal

from openpyxl import Workbook

from raya.checador import (_revisar_dia, jornadas_desde_marcas, jornadas_desde_reloj, leer_renglones,
                           numero_desde_codigo)

PERMITIDOS = {"T0008": 8, "T0012": 12}


def _marcas(*lecturas):
    return [{"fecha_hora": f, "codigo": c} for f, c in lecturas]


def test_codigo_del_gafete():
    assert numero_desde_codigo("RAYA-T0008") == "T0008"
    assert numero_desde_codigo(" t0008 ") == "T0008"


def test_turno_de_noche_cruza_la_medianoche():
    # El panadero entra el lunes 22:00 y sale el martes 06:05: es UNA jornada, no dos días a medias
    jornadas, abiertas, _ = jornadas_desde_marcas(_marcas(
        ("19/10/2026 22:00:00", "RAYA-T0008"), ("20/10/2026 06:05:00", "RAYA-T0008")), PERMITIDOS)
    assert jornadas == [(8, datetime(2026, 10, 19, 22, 0), datetime(2026, 10, 20, 6, 5))]
    assert abiertas == 0


def test_lectura_doble_se_ignora_y_codigo_ajeno_se_reporta():
    jornadas, _, desconocidos = jornadas_desde_marcas(_marcas(
        ("19/10/2026 05:58:00", "RAYA-T0008"), ("19/10/2026 05:58:40", "RAYA-T0008"),   # leyó dos veces
        ("19/10/2026 14:02:00", "RAYA-T0008"), ("19/10/2026 06:00:00", "RAYA-T9999")), PERMITIDOS)
    assert jornadas == [(8, datetime(2026, 10, 19, 5, 58), datetime(2026, 10, 19, 14, 2))]
    assert desconocidos == {"T9999"}


def test_jornada_sin_salida_queda_abierta():
    jornadas, abiertas, _ = jornadas_desde_marcas(_marcas(
        ("19/10/2026 06:00:00", "RAYA-T0012"), ("20/10/2026 06:01:00", "RAYA-T0012")), PERMITIDOS)
    # 24 h después no es la salida (más de 16 h): son dos entradas sin cerrar
    assert abiertas == 2 and all(salida is None for _, _, salida in jornadas)


def test_formato_de_reloj_checador_con_salida_al_dia_siguiente():
    jornadas, _, _ = jornadas_desde_reloj([{"numero_empleado": "T0008", "fecha": "19/10/2026", "entrada": "22:00",
                                            "salida": "06:00"}], PERMITIDOS)
    assert jornadas[0][2] == datetime(2026, 10, 20, 6, 0)


def test_lee_el_excel_del_escaner(tmp_path):
    libro = Workbook()
    hoja = libro.active
    hoja.append(["Fecha hora", "Codigo"])
    hoja.append([datetime(2026, 10, 19, 6, 0), "RAYA-T0008"])
    libro.save(tmp_path / "escaner.xlsx")
    renglones = leer_renglones(tmp_path / "escaner.xlsx")
    assert renglones == [{"fecha_hora": datetime(2026, 10, 19, 6, 0), "codigo": "RAYA-T0008"}]


def test_propuestas_de_un_dia():
    lunes = date(2026, 10, 19)
    turno = dict(hora_entrada=time(6, 0), horas_turno=Decimal(8), descanso=0, ingreso=date(2020, 1, 1), festivos=set())
    # Sin registro en día laborable: falta
    assert _revisar_dia(8, lunes, jornadas=[], **turno)[0][0] == "FALTA"
    # Entró 6:25 (25 min tarde) y salió 16:00: retardo y 1.5 h extra (9.58 h trabajadas, se baja a medias horas)
    propuesta = _revisar_dia(8, lunes, jornadas=[(datetime(2026, 10, 19, 6, 25), datetime(2026, 10, 19, 16, 0))],
                             **turno)
    assert [p[0] for p in propuesta] == ["RETARDO", "HORAS_EXTRA"]
    assert propuesta[1][1] == Decimal("1.5")
    # El domingo es su descanso: no se propone nada
    assert _revisar_dia(8, date(2026, 10, 25), jornadas=[], **turno) == []
