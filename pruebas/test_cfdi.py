"""
CFDI: armar, sellar, validar contra los XSD oficiales y timbrar con el PAC simulado.
Necesita los certificados de prueba (herramientas/generar_csd_prueba.py).
"""
from datetime import datetime
from decimal import Decimal as D

import pytest
from lxml import etree

from raya import ajustes, cfdi
from raya.pac_simulado import PacSimulado

CSD = ajustes.ALMACEN / "MHT150312QK8" / "csd"


@pytest.fixture
def certificado_y_llave():
    if not (CSD / "00001000000700000001.key").exists():
        pytest.skip("Faltan los CSD de prueba: correr herramientas/generar_csd_prueba.py")
    return cfdi.abrir_csd(CSD / "00001000000700000001.cer", CSD / "00001000000700000001.key",
                          "12345678a", "MHT150312QK8")


def _datos():
    return cfdi.DatosCfdi(
        serie="NOM", folio=1, fecha=datetime.now().strftime("%Y-%m-%dT%H:%M:%S"), lugar_expedicion="72000",
        emisor_rfc="MHT150312QK8", emisor_nombre="MOLINOS Y HORNOS TEOCINTLE", registro_patronal="E7012345105",
        receptor_rfc="GOLS900115AB1", receptor_nombre="SANTIAGO GONZALEZ LOPEZ", receptor_cp="72000",
        curp="GOLS900115HPLNPR09", nss="75159012345", fecha_ingreso="2019-03-04", antiguedad="P397W",
        tipo_contrato="01", tipo_jornada="02", numero_empleado="T0010", departamento="Planta de producción",
        puesto="Panadero", riesgo_puesto="2", periodicidad="02", clabe="012650400000079190",
        sbc=D("501.16"), sdi=D("501.16"), entidad="PUE",
        fecha_pago="2026-10-17", fecha_inicial="2026-10-12", fecha_final="2026-10-18", dias_pagados=D(7),
        percepciones=[("001", "SUELDO", "Sueldo", D("3290.00"), D("0"), None),
                      ("019", "HORAS_EXTRA_DOBLES", "Horas extra dobles", D("150.00"), D("150.00"), ("01", D(4))),
                      ("029", "VALES_DESPENSA", "Vales de despensa", D("0"), D("276.32"), None)],
        deducciones=[("002", "ISR", "ISR retenido", D("411.55")), ("001", "IMSS", "Cuotas IMSS", D("87.51"))],
        subsidio_causado=D("0"))


def test_cadena_original_empieza_como_dice_el_sat(certificado_y_llave):
    arbol = cfdi.armar_comprobante(_datos())
    cadena = cfdi.cadena_original(arbol)
    assert cadena.startswith("||4.0|NOM|1|")          # versión, serie, folio
    assert "|N|01|PUE|72000|" in cadena                 # tipo, exportación, método, lugar
    assert "|1.2|O|2026-10-17|" in cadena                # nómina 1.2 ordinaria y su fecha de pago
    assert cadena.endswith("||")


def test_armar_sellar_validar_y_timbrar(certificado_y_llave):
    certificado, llave = certificado_y_llave
    arbol = cfdi.sellar(cfdi.armar_comprobante(_datos()), certificado, llave)
    assert cfdi.validar_esquema(arbol) == []
    assert cfdi.sello_es_valido(cfdi.cadena_original(arbol), arbol.getroot().get("Sello"), certificado)

    resultado = PacSimulado().timbrar(cfdi.a_bytes(arbol))
    assert resultado.exito, resultado.mensaje
    timbrado = etree.fromstring(resultado.xml)
    timbre = timbrado.find(f".//{{{cfdi.NS_TFD}}}TimbreFiscalDigital")
    assert timbre.get("UUID") == resultado.uuid
    assert b"SIN VALIDEZ FISCAL" in resultado.xml
    assert cfdi.validar_esquema(etree.ElementTree(timbrado)) == []


def test_el_pac_detecta_un_xml_alterado(certificado_y_llave):
    certificado, llave = certificado_y_llave
    arbol = cfdi.sellar(cfdi.armar_comprobante(_datos()), certificado, llave)
    arbol.getroot().set("Total", "9999.99")               # alguien "le sube" el neto después de sellar
    resultado = PacSimulado().timbrar(cfdi.a_bytes(arbol))
    assert not resultado.exito and resultado.codigo == "PAC301"


def test_contrasena_equivocada_del_csd():
    if not (CSD / "00001000000700000001.key").exists():
        pytest.skip("Faltan los CSD de prueba")
    with pytest.raises(cfdi.ErrorDeCfdi, match="contraseña"):
        cfdi.abrir_csd(CSD / "00001000000700000001.cer", CSD / "00001000000700000001.key", "otra", "MHT150312QK8")
