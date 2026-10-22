"""
PAC SIMULADO: hace lo que hace un Proveedor Autorizado de Certificación, sin cobrar
y sin validez fiscal.

Qué revisa un PAC real antes de timbrar (y qué revisa este)
-----------------------------------------------------------
  1. Que el XML cumpla el esquema oficial (XSD).
  2. Que el certificado del comprobante lo haya emitido la autoridad (aquí: la AC de pruebas).
  3. Que el certificado esté vigente y sea del RFC emisor.
  4. Que el SELLO corresponda a la cadena original (nadie alteró el XML después de firmarlo).
  5. Que la fecha de emisión no tenga más de 72 horas ni sea del futuro.
  6. Que ese mismo comprobante no se haya timbrado antes (si sí, regresa el mismo UUID).
Si todo pasa, agrega el TimbreFiscalDigital 1.1: un UUID (folio fiscal único en el
mundo), la fecha de timbrado y el sello del "SAT" (aquí, la llave del PAC simulado).

Su interfaz es la de un servicio: recibe bytes, regresa un resultado. Para usar un
PAC real solo hay que escribir otra clase con el mismo método timbrar().
"""
import base64
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from cryptography import x509
from cryptography.hazmat.primitives import serialization
from lxml import etree

from raya import ajustes, cfdi
from raya.validaciones import digito_verificador_rfc

CARPETA_PAC = ajustes.ALMACEN / "_pac_pruebas"
RFC_PAC = "RPS260101AB" + digito_verificador_rfc("RPS260101AB")      # RFC ficticio del PAC simulado


@dataclass
class ResultadoTimbrado:
    exito: bool
    xml: bytes | None = None
    uuid: str | None = None
    fecha_timbrado: str | None = None
    numero_certificado_sat: str | None = None
    codigo: str | None = None
    mensaje: str | None = None


class PacSimulado:
    def __init__(self):
        self.certificado = x509.load_der_x509_certificate((CARPETA_PAC / "pac.cer").read_bytes())
        self.llave = serialization.load_der_private_key((CARPETA_PAC / "pac.key").read_bytes(), None)
        self.ac = x509.load_der_x509_certificate((CARPETA_PAC / "ac_pruebas.cer").read_bytes())
        self.ya_timbrados = {}          # sello del comprobante -> resultado (paso 6)

    def timbrar(self, xml_sellado):
        try:
            arbol = etree.ElementTree(etree.fromstring(xml_sellado, cfdi._parser()))
        except etree.XMLSyntaxError as error:
            return ResultadoTimbrado(False, codigo="PAC101", mensaje=f"El XML está mal formado: {error}")
        raiz = arbol.getroot()

        errores = cfdi.validar_esquema(arbol)                                              # 1
        if errores:
            return ResultadoTimbrado(False, codigo="PAC102", mensaje="No cumple el XSD: " + "; ".join(errores[:3]))

        certificado = x509.load_der_x509_certificate(base64.b64decode(raiz.get("Certificado")))
        if certificado.issuer != self.ac.subject:                                         # 2
            return ResultadoTimbrado(False, codigo="PAC201", mensaje="El certificado no lo emitió la autoridad.")
        ahora = datetime.now()
        ahora_utc = datetime.now(timezone.utc)
        if not certificado.not_valid_before_utc <= ahora_utc <= certificado.not_valid_after_utc:   # 3
            return ResultadoTimbrado(False, codigo="PAC202", mensaje="El certificado no está vigente.")
        rfc_emisor = raiz.find(f"{{{cfdi.NS_CFDI}}}Emisor").get("Rfc")
        if cfdi.rfc_del_certificado(certificado) != rfc_emisor:
            return ResultadoTimbrado(False, codigo="PAC203", mensaje="El certificado no es del RFC emisor.")
        if cfdi.numero_de_certificado(certificado) != raiz.get("NoCertificado"):
            return ResultadoTimbrado(False, codigo="PAC204", mensaje="NoCertificado no coincide con el certificado.")

        sello = raiz.get("Sello")
        if not cfdi.sello_es_valido(cfdi.cadena_original(arbol), sello, certificado):     # 4
            return ResultadoTimbrado(False, codigo="PAC301",
                                     mensaje="El sello no corresponde: el XML se alteró después de sellarse.")

        fecha = datetime.strptime(raiz.get("Fecha"), "%Y-%m-%dT%H:%M:%S")                 # 5
        if fecha > ahora + timedelta(minutes=5) or ahora - fecha > timedelta(hours=72):
            return ResultadoTimbrado(False, codigo="PAC401",
                                     mensaje="La fecha de emisión tiene más de 72 horas o es futura.")

        if sello in self.ya_timbrados:                                                    # 6
            return self.ya_timbrados[sello]

        resultado = self._agregar_timbre(arbol, sello, ahora)
        self.ya_timbrados[sello] = resultado
        return resultado

    def _agregar_timbre(self, arbol, sello_cfd, ahora):
        folio_fiscal = str(uuid.uuid4()).upper()
        fecha_timbrado = ahora.strftime("%Y-%m-%dT%H:%M:%S")
        numero_sat = cfdi.numero_de_certificado(self.certificado)
        complemento = arbol.getroot().find(f"{{{cfdi.NS_CFDI}}}Complemento")
        timbre = etree.SubElement(complemento, f"{{{cfdi.NS_TFD}}}TimbreFiscalDigital",
                                  nsmap={"tfd": cfdi.NS_TFD})
        timbre.set(f"{{{cfdi.NS_XSI}}}schemaLocation",
                   f"{cfdi.NS_TFD} http://www.sat.gob.mx/sitio_internet/cfd/TimbreFiscalDigital/TimbreFiscalDigitalv11.xsd")
        for nombre, valor in [("Version", "1.1"), ("UUID", folio_fiscal), ("FechaTimbrado", fecha_timbrado),
                              ("RfcProvCertif", RFC_PAC), ("SelloCFD", sello_cfd),
                              ("NoCertificadoSAT", numero_sat), ("SelloSAT", "")]:
            timbre.set(nombre, valor)
        timbre.set("SelloSAT", cfdi.firmar(cfdi.cadena_original_tfd(timbre), self.llave))
        return ResultadoTimbrado(True, xml=cfdi.a_bytes(arbol), uuid=folio_fiscal, fecha_timbrado=fecha_timbrado,
                                 numero_certificado_sat=numero_sat)
