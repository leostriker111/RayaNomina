"""
Prueba de punta a punta del ciclo de un periodo contra la base real:
calcular -> enviar a autorización -> el Director autoriza -> ya no se puede recalcular.

Cada prueba crea su PROPIO periodo (semana 43 o quincena 20) y lo borra al final,
para no tocar los periodos de demostración (que ya pueden estar timbrados y cerrados:
la base no deja borrar recibos que tienen CFDI, como debe ser).
"""
from datetime import date
from decimal import Decimal

import psycopg
import pytest

from raya.acceso import Acceso
from raya.nomina import ErrorDeNomina, Nomina


def _sesion(correo, contrasena):
    try:
        return Acceso().entrar(correo, contrasena)
    except psycopg.OperationalError:
        pytest.skip("PostgreSQL no está disponible")


def _como_superusuario():
    try:
        return psycopg.connect(dbname="nomina", user="postgres", host="localhost", connect_timeout=5)
    except psycopg.OperationalError:
        pytest.skip("PostgreSQL no está disponible")


@pytest.fixture
def periodo_temporal():
    """Crea periodos de prueba y al final los borra (como superusuario: la app no puede)."""
    creados = []

    def crear(periodicidad, numero, inicio, fin, pago, dias):
        with _como_superusuario() as conexion:
            (id_periodo,) = conexion.execute(
                "INSERT INTO periodo (id_empresa, periodicidad_pago, anio, numero, fecha_inicio, fecha_fin, "
                "                     fecha_pago, dias_pago) VALUES (1, %s, 2026, %s, %s, %s, %s, %s) "
                "RETURNING id_periodo", (periodicidad, numero, inicio, fin, pago, dias)).fetchone()
        creados.append(id_periodo)
        return id_periodo

    yield crear
    with _como_superusuario() as conexion:
        # Modo de mantenimiento: apaga los triggers SOLO en esta transacción, para poder
        # borrar un periodo de prueba que ya quedó autorizado (la app nunca puede hacer esto).
        conexion.execute("SET LOCAL session_replication_role = replica")
        for id_periodo in creados:
            conexion.execute("DELETE FROM recibo_concepto WHERE id_recibo IN "
                             "(SELECT id_recibo FROM recibo WHERE id_periodo = %s)", (id_periodo,))
            conexion.execute("DELETE FROM recibo WHERE id_periodo = %s", (id_periodo,))
            conexion.execute("UPDATE incidencia SET id_periodo = NULL WHERE id_periodo = %s", (id_periodo,))
            conexion.execute("DELETE FROM periodo WHERE id_periodo = %s", (id_periodo,))


def test_ciclo_semana_temporal(periodo_temporal):
    id_periodo = periodo_temporal("02", 50, date(2026, 12, 7), date(2026, 12, 13), date(2026, 12, 12), 7)
    nominas = Nomina(_sesion("nominas@teocintle.example", "Nominas2026raya"))
    direccion = Nomina(_sesion("direccion@teocintle.example", "Direccion2026"))
    supervisor = Nomina(_sesion("supervisor.planta@teocintle.example", "Planta2026sup"))

    with pytest.raises(ErrorDeNomina):
        supervisor.calcular(id_periodo)              # un supervisor no calcula nóminas

    nominas.calcular(id_periodo)
    recibos = nominas.recibos(id_periodo)
    assert len(recibos) == 35                        # 40 menos los 5 de administración (quincenales)
    for _, numero, _, _, _, percepciones, deducciones, neto in recibos:
        assert neto >= 0
        assert neto == percepciones - deducciones

    empleados, percepciones, deducciones, neto, costo = nominas.resumen(id_periodo)
    assert empleados == 35 and costo > 0

    with pytest.raises(ErrorDeNomina):
        nominas.autorizar(id_periodo)                # Nóminas no autoriza
    nominas.enviar_a_autorizacion(id_periodo)
    direccion.autorizar(id_periodo)
    with pytest.raises(ErrorDeNomina):
        nominas.calcular(id_periodo)                 # autorizado: ya no se recalcula


def test_quincena_administracion(periodo_temporal):
    id_periodo = periodo_temporal("04", 23, date(2026, 12, 1), date(2026, 12, 15), date(2026, 12, 15), 15)
    nominas = Nomina(_sesion("nominas@teocintle.example", "Nominas2026raya"))
    nominas.calcular(id_periodo)
    recibos = nominas.recibos(id_periodo)
    assert len(recibos) == 5
    director = [r for r in recibos if r[1] == "T0001"][0]
    # 2,600 × 15 = 39,000 de sueldo; con ISR e IMSS el neto tiene que quedar abajo de lo bruto
    assert director[5] > Decimal("39000") and director[7] < director[5]


def test_ni_el_superusuario_reabre_un_periodo_cerrado(periodo_temporal):
    id_periodo = periodo_temporal("02", 51, date(2026, 12, 14), date(2026, 12, 20), date(2026, 12, 19), 7)
    with _como_superusuario() as conexion:
        with pytest.raises(psycopg.errors.CheckViolation, match="no puede pasar"):
            conexion.execute("UPDATE periodo SET estado = 'CERRADO' WHERE id_periodo = %s", (id_periodo,))


def test_horas_extra_triples_en_el_recibo_real():
    """El chofer T0025 hizo 11 h extra en la semana 42: 9 dobles y 2 triples."""
    nominas = Nomina(_sesion("nominas@teocintle.example", "Nominas2026raya"))
    recibos = nominas.recibos(1)
    if not recibos:
        pytest.skip("La semana 42 no está calculada (correr herramientas/demo_ciclo_completo.py 1)")
    chofer = [r for r in recibos if r[1] == "T0025"][0]
    claves = {fila[1]: fila for fila in nominas.conceptos_del_recibo(chofer[0])}
    assert "HORAS_EXTRA_DOBLES" in claves and "HORAS_EXTRA_TRIPLES" in claves
