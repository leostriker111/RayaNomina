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

    crear.registrar = creados.append        # para los periodos que abre la propia aplicación
    yield crear
    with _como_superusuario() as conexion:
        # Modo de mantenimiento: apaga los triggers SOLO en esta transacción, para poder
        # borrar un periodo de prueba que ya quedó autorizado (la app nunca puede hacer esto).
        conexion.execute("SET LOCAL session_replication_role = replica")
        for id_periodo in creados:
            recibos = "(SELECT id_recibo FROM recibo WHERE id_periodo = %s)"
            conexion.execute(f"DELETE FROM correo WHERE id_cfdi IN (SELECT id_cfdi FROM cfdi WHERE id_recibo IN "
                             f"{recibos})", (id_periodo,))
            conexion.execute(f"DELETE FROM cfdi WHERE id_recibo IN {recibos}", (id_periodo,))
            conexion.execute("DELETE FROM dispersion WHERE id_periodo = %s", (id_periodo,))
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


def test_rechazo_de_direccion_regresa_a_nominas(periodo_temporal):
    id_periodo = periodo_temporal("02", 52, date(2026, 12, 21), date(2026, 12, 27), date(2026, 12, 26), 7)
    nominas = Nomina(_sesion("nominas@teocintle.example", "Nominas2026raya"))
    direccion = Nomina(_sesion("direccion@teocintle.example", "Direccion2026"))
    nominas.calcular(id_periodo)
    nominas.enviar_a_autorizacion(id_periodo)
    with pytest.raises(ErrorDeNomina):
        direccion.rechazar(id_periodo, "")                # rechazar exige motivo
    direccion.rechazar(id_periodo, "Revisar las horas extra de reparto")
    estado = {p[0]: p[7] for p in nominas.periodos()}[id_periodo]
    assert estado == "RECHAZADO"
    nominas.calcular(id_periodo)                          # se corrige y se recalcula
    assert {p[0]: p[7] for p in nominas.periodos()}[id_periodo] == "CALCULADO"


def test_abrir_la_siguiente_semana(periodo_temporal):
    nominas = Nomina(_sesion("nominas@teocintle.example", "Nominas2026raya"))
    id_periodo = nominas.abrir_periodo("02")
    periodo_temporal.registrar(id_periodo)
    nuevo = {p[0]: p for p in nominas.periodos()}[id_periodo]
    # Semana de lunes a domingo, pagada el sábado, que sigue a la última que había
    assert (nuevo[5] - nuevo[4]).days == 6 and (nuevo[5] - nuevo[6]).days == 1 and nuevo[7] == "ABIERTO"


def test_aguinaldo_de_punta_a_punta(periodo_temporal):
    """Nómina extraordinaria: 40 recibos de aguinaldo, timbrados como TipoNomina E y periodicidad 99."""
    from lxml import etree

    from raya import ajustes, cfdi
    from raya.entrega import Entrega
    nominas_sesion = _sesion("nominas@teocintle.example", "Nominas2026raya")
    nominas = Nomina(nominas_sesion)
    id_periodo = nominas.abrir_extraordinaria("AGUINALDO", date(2026, 12, 18))
    periodo_temporal.registrar(id_periodo)
    nominas.calcular(id_periodo)
    recibos = nominas.recibos(id_periodo)
    assert len(recibos) == 40                                   # semanales y quincenales juntos
    nominas.enviar_a_autorizacion(id_periodo)
    Nomina(_sesion("direccion@teocintle.example", "Direccion2026")).autorizar(id_periodo)
    entrega = Entrega(nominas_sesion)
    entrega.dispersar(id_periodo)
    if not (ajustes.ALMACEN / "MHT150312QK8" / "csd" / "00001000000700000001.key").exists():
        pytest.skip("Faltan los CSD de prueba")
    resultado = entrega.timbrar(id_periodo, "12345678a")
    assert resultado["timbrados"] == 40 and not resultado["rechazados"]
    with _como_superusuario() as conexion:
        (ruta,) = conexion.execute(
            "SELECT a.ruta_relativa FROM cfdi c JOIN archivo a ON a.id_archivo = c.id_archivo_xml "
            "JOIN recibo r ON r.id_recibo = c.id_recibo WHERE r.id_periodo = %s LIMIT 1", (id_periodo,)).fetchone()
    arbol = etree.parse(str(ajustes.ALMACEN / ruta))
    nomina = arbol.find(f".//{{{cfdi.NS_NOMINA}}}Nomina")
    assert nomina.get("TipoNomina") == "E"
    assert arbol.find(f".//{{{cfdi.NS_NOMINA}}}Receptor").get("PeriodicidadPago") == "99"
    assert arbol.find(f".//{{{cfdi.NS_NOMINA}}}Percepcion").get("TipoPercepcion") == "002"
    assert cfdi.validar_esquema(arbol) == []


def test_ptu_excluye_a_la_direccion_y_reparte_el_monto(periodo_temporal):
    nominas = Nomina(_sesion("nominas@teocintle.example", "Nominas2026raya"))
    id_periodo = nominas.abrir_extraordinaria("PTU", date(2026, 5, 29), "250000")
    periodo_temporal.registrar(id_periodo)
    avisos = nominas.calcular(id_periodo)
    assert any("127-I" in aviso for aviso in avisos)                 # director y gerentes no participan
    recibos = nominas.recibos(id_periodo)
    numeros = {r[1] for r in recibos}
    assert "T0001" not in numeros                                     # el director general
    with _como_superusuario() as conexion:
        (repartido,) = conexion.execute(
            "SELECT sum(importe_gravado + importe_exento) FROM recibo_concepto rc JOIN recibo r USING (id_recibo) "
            "WHERE r.id_periodo = %s AND rc.clave_concepto = 'PTU'", (id_periodo,)).fetchone()
    # Nadie llega al tope de 3 meses con este monto: se reparte todo (salvo centavos de redondeo)
    assert abs(repartido - Decimal("250000")) < Decimal("1.00")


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
