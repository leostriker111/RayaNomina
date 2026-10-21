"""
Prueba de punta a punta del ciclo de un periodo contra la base real:
calcular -> enviar a autorización -> el Director autoriza -> ya no se puede recalcular.
Necesita la base creada con herramientas/crear_todo.ps1.
"""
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


@pytest.fixture
def periodos_abiertos():
    """
    Deja los periodos 1 y 2 como recién creados, para que la prueba se pueda correr
    muchas veces. Lo hace como superusuario, porque la app (a propósito) no puede
    regresar un periodo autorizado.
    """
    try:
        conexion = psycopg.connect(dbname="nomina", user="postgres", host="localhost", connect_timeout=5)
    except psycopg.OperationalError:
        pytest.skip("PostgreSQL no está disponible")
    with conexion:
        conexion.execute("UPDATE periodo SET estado = 'ABIERTO', autorizado_por = NULL, autorizado_en = NULL "
                         "WHERE id_periodo IN (1, 2)")
        conexion.execute("DELETE FROM recibo_concepto WHERE id_recibo IN (SELECT id_recibo FROM recibo "
                         "WHERE id_periodo IN (1, 2) AND id_recibo NOT IN (SELECT id_recibo FROM cfdi))")
        conexion.execute("DELETE FROM recibo WHERE id_periodo IN (1, 2) AND id_recibo NOT IN (SELECT id_recibo FROM cfdi)")
    yield


def test_ciclo_semana_42(periodos_abiertos):
    nominas = Nomina(_sesion("nominas@teocintle.example", "Nominas2026raya"))
    direccion = Nomina(_sesion("direccion@teocintle.example", "Direccion2026"))
    supervisor = Nomina(_sesion("supervisor.planta@teocintle.example", "Planta2026sup"))

    with pytest.raises(ErrorDeNomina):
        supervisor.calcular(1)                       # un supervisor no calcula nóminas

    nominas.calcular(1)
    recibos = nominas.recibos(1)
    assert len(recibos) == 35                        # 40 menos los 5 de administración (quincenales)
    for _, numero, _, _, _, percepciones, deducciones, neto in recibos:
        assert neto >= 0
        assert neto == percepciones - deducciones

    # El chofer T0025 hizo 11 h extra: 9 dobles y 2 triples (dentro del límite legal de 2026)
    chofer = [r for r in recibos if r[1] == "T0025"][0]
    claves = {fila[1]: fila for fila in nominas.conceptos_del_recibo(chofer[0])}
    assert claves["HORAS_EXTRA_DOBLES"] and claves["HORAS_EXTRA_TRIPLES"]

    empleados, percepciones, deducciones, neto, costo = nominas.resumen(1)
    assert empleados == 35 and costo > 0

    with pytest.raises(ErrorDeNomina):
        nominas.autorizar(1)                         # Nóminas no autoriza
    nominas.enviar_a_autorizacion(1)
    direccion.autorizar(1)
    with pytest.raises(ErrorDeNomina):
        nominas.calcular(1)                          # autorizado: ya no se recalcula


def test_quincena_administracion(periodos_abiertos):
    nominas = Nomina(_sesion("nominas@teocintle.example", "Nominas2026raya"))
    nominas.calcular(2)
    recibos = nominas.recibos(2)
    assert len(recibos) == 5
    director = [r for r in recibos if r[1] == "T0001"][0]
    # 2,600 × 15 = 39,000 de sueldo; con ISR e IMSS el neto tiene que quedar abajo de lo bruto
    assert director[5] > Decimal("39000") and director[7] < director[5]
