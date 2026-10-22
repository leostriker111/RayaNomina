"""
CFDI 4.0 con complemento de nómina 1.2: armar el XML, sellarlo y validarlo.

Cómo se "firma" un CFDI, en cuatro pasos
----------------------------------------
1. Se arma el XML con los datos del recibo.
2. Se saca la CADENA ORIGINAL: todos los valores importantes del XML, en un orden
   fijo, separados por "|". La define el SAT con una hoja XSLT oficial
   (cadenaoriginal_4_0.xslt); aquí se usa esa misma hoja, no una imitación.
3. Se FIRMA la cadena con la llave privada del CSD (RSA con SHA-256) y el
   resultado, en Base64, es el atributo Sello.
4. Se agrega el certificado (la llave PÚBLICA) para que cualquiera pueda
   comprobar el sello: si alguien cambia un solo centavo del XML, la cadena
   cambia y el sello ya no coincide.

Este módulo no toca la base de datos: recibe datos y regresa bytes.
"""
import base64
import math
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from lxml import etree

from raya import ajustes

NS_CFDI = "http://www.sat.gob.mx/cfd/4"
NS_NOMINA = "http://www.sat.gob.mx/nomina12"
NS_TFD = "http://www.sat.gob.mx/TimbreFiscalDigital"
NS_XSI = "http://www.w3.org/2001/XMLSchema-instance"
UBICACION_ESQUEMAS = (
    f"{NS_CFDI} http://www.sat.gob.mx/sitio_internet/cfd/4/cfdv40.xsd "
    f"{NS_NOMINA} http://www.sat.gob.mx/sitio_internet/cfd/nomina/nomina12.xsd"
)
LEYENDA_PRUEBA = (" DOCUMENTO DE PRUEBA SIN VALIDEZ FISCAL. Generado por Raya (proyecto escolar) "
                  "y timbrado por un PAC SIMULADO. Los RFC, CURP y certificados son ficticios. ")


class ErrorDeCfdi(Exception):
    """El XML no se pudo armar, sellar o no pasó la validación."""


# =============================================================================
#  Archivos oficiales del SAT sin internet
# =============================================================================

class ResolvedorSAT(etree.Resolver):
    """
    Los XSD y XSLT del SAT se mencionan entre sí con direcciones de internet
    (http://www.sat.gob.mx/...). Este "resolvedor" le dice a lxml que, en vez de
    descargarlos, use las copias locales de escolar/fuentes_oficiales/sat/.
    A las XSLT de complementos que no se usan (donatarias, divisas...) les da
    una hoja vacía, porque un recibo de nómina nunca los trae.
    """
    LOCALES = {"cfdv40.xsd", "nomina12.xsd", "TimbreFiscalDigitalv11.xsd", "catCFDI.xsd", "tdCFDI.xsd",
               "catNomina.xsd", "utilerias.xslt", "nomina12.xslt", "cadenaoriginal_4_0.xslt",
               "cadenaoriginal_TFD_1_1.xslt"}
    HOJA_VACIA = b'<xsl:stylesheet version="2.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform"/>'

    def resolve(self, url, id_publico, contexto):
        nombre = url.rsplit("/", 1)[-1]
        if nombre in self.LOCALES:
            return self.resolve_filename(str(ajustes.SAT / nombre), contexto)
        if nombre.endswith(".xslt"):
            return self.resolve_string(self.HOJA_VACIA, contexto)
        return None


def _parser():
    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    parser.resolvers.add(ResolvedorSAT())
    return parser


_transformaciones = {}


def _transformacion(nombre_xslt, url_oficial):
    """Carga una XSLT del SAT una sola vez (compilarla tarda; usarla es rápido)."""
    if nombre_xslt not in _transformaciones:
        hoja = etree.parse(str(ajustes.SAT / nombre_xslt), _parser(), base_url=url_oficial)
        _transformaciones[nombre_xslt] = etree.XSLT(hoja)
    return _transformaciones[nombre_xslt]


def _hoja_cadena_cfdi():
    """
    La XSLT oficial del CFDI 4.0 incluye las de ~35 complementos (donatarias, carta
    porte, comercio exterior...). Se probó darles hojas vacías y libxslt falla EN
    SILENCIO (cadena vacía). Por eso se carga el texto oficial tal cual, se le quitan
    los <xsl:include> y se le agregan solo los dos que un recibo de nómina usa:
    utilerías (Requerido / Opcional) y nómina 1.2. Las plantillas del SAT no se tocan.
    """
    if "cfdi" not in _transformaciones:
        texto = (ajustes.SAT / "cadenaoriginal_4_0.xslt").read_bytes()
        texto = re.sub(rb"<xsl:include href=\"[^\"]*\"\s*/>", b"", texto)
        locales = b'<xsl:include href="utilerias.xslt"/><xsl:include href="nomina12.xslt"/>'
        texto = texto.replace(b'<xsl:template match="/">', locales + b'<xsl:template match="/">', 1)
        hoja = etree.fromstring(texto, base_url=(ajustes.SAT / "cadenaoriginal_4_0.xslt").as_uri())
        _transformaciones["cfdi"] = etree.XSLT(hoja)
    return _transformaciones["cfdi"]


def cadena_original(arbol):
    """Paso 2: aplica la XSLT oficial del CFDI 4.0 con la de nómina 1.2."""
    return str(_hoja_cadena_cfdi()(arbol))


def cadena_original_tfd(nodo_timbre):
    """La cadena del Timbre Fiscal Digital (la firma el PAC, no la empresa)."""
    xslt = _transformacion("cadenaoriginal_TFD_1_1.xslt",
                           "http://www.sat.gob.mx/sitio_internet/cfd/TimbreFiscalDigital/cadenaoriginal_TFD_1_1.xslt")
    return str(xslt(etree.ElementTree(nodo_timbre)))


_esquema = None


def validar_esquema(arbol):
    """
    RF-CFD-03. Valida contra los XSD oficiales (CFDI 4.0 + nómina 1.2 + TFD 1.1).
    Se arma un esquema "envoltura" que importa los tres, para que también se
    revise lo que va dentro de cfdi:Complemento. Regresa la lista de errores.
    """
    global _esquema
    if _esquema is None:
        envoltura = f"""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
            <xs:import namespace="{NS_CFDI}" schemaLocation="http://www.sat.gob.mx/sitio_internet/cfd/4/cfdv40.xsd"/>
            <xs:import namespace="{NS_NOMINA}" schemaLocation="http://www.sat.gob.mx/sitio_internet/cfd/nomina/nomina12.xsd"/>
            <xs:import namespace="{NS_TFD}" schemaLocation="http://www.sat.gob.mx/sitio_internet/cfd/TimbreFiscalDigital/TimbreFiscalDigitalv11.xsd"/>
        </xs:schema>"""
        _esquema = etree.XMLSchema(etree.fromstring(envoltura.encode(), _parser()))
    if _esquema.validate(arbol):
        return []
    return [f"línea {e.line}: {e.message}" for e in _esquema.error_log]


# =============================================================================
#  CSD: leer, comprobar y firmar
# =============================================================================

def numero_de_certificado(certificado):
    """El SAT guarda el número de 20 dígitos como texto dentro del serial (ver herramientas/generar_csd_prueba.py)."""
    texto_hex = format(certificado.serial_number, "x")
    if len(texto_hex) % 2:
        texto_hex = "0" + texto_hex
    return bytes.fromhex(texto_hex).decode("ascii")


def rfc_del_certificado(certificado):
    """El RFC va en el atributo x500UniqueIdentifier del sujeto: 'MHT150312QK8 / '."""
    for atributo in certificado.subject:
        if atributo.oid == x509.oid.NameOID.X500_UNIQUE_IDENTIFIER:
            return atributo.value.split("/")[0].strip()
    return None


def abrir_csd(ruta_cer, ruta_key, contrasena, rfc_esperado):
    """
    RF-EMP-03. Abre el CSD y comprueba, con mensajes claros:
      la contraseña abre la llave · la llave es de ese certificado ·
      el certificado está vigente · es del RFC de la empresa.
    """
    certificado = x509.load_der_x509_certificate(Path(ruta_cer).read_bytes())
    try:
        llave = serialization.load_der_private_key(Path(ruta_key).read_bytes(), contrasena.encode())
    except (ValueError, TypeError):
        raise ErrorDeCfdi("La contraseña de la llave privada (.key) no es correcta.")
    if llave.public_key().public_numbers() != certificado.public_key().public_numbers():
        raise ErrorDeCfdi("La llave privada (.key) no corresponde a ese certificado (.cer).")
    ahora = datetime.now(timezone.utc)
    if not certificado.not_valid_before_utc <= ahora <= certificado.not_valid_after_utc:
        raise ErrorDeCfdi("El certificado no está vigente.")
    if rfc_del_certificado(certificado) != rfc_esperado:
        raise ErrorDeCfdi(f"El certificado es del RFC {rfc_del_certificado(certificado)}, no de {rfc_esperado}.")
    return certificado, llave


def firmar(texto, llave):
    """RSA con SHA-256 y relleno PKCS#1 v1.5, en Base64: como lo pide el Anexo 20."""
    firma = llave.sign(texto.encode("utf-8"), padding.PKCS1v15(), hashes.SHA256())
    return base64.b64encode(firma).decode("ascii")


def sello_es_valido(texto, sello, certificado):
    try:
        certificado.public_key().verify(base64.b64decode(sello), texto.encode("utf-8"),
                                        padding.PKCS1v15(), hashes.SHA256())
        return True
    except Exception:
        return False


def sellar(arbol, certificado, llave):
    """Pasos 2 a 4: pone NoCertificado y Certificado, calcula la cadena y la firma."""
    raiz = arbol.getroot()
    raiz.set("NoCertificado", numero_de_certificado(certificado))
    raiz.set("Certificado", base64.b64encode(certificado.public_bytes(serialization.Encoding.DER)).decode("ascii"))
    raiz.set("Sello", "")                         # el Sello no forma parte de su propia cadena
    raiz.set("Sello", firmar(cadena_original(arbol), llave))
    return arbol


# =============================================================================
#  Armar el XML
# =============================================================================

@dataclass
class DatosCfdi:
    """Todo lo que el XML necesita. Lo llena entrega.py desde la base."""
    serie: str
    folio: int
    fecha: str                      # AAAA-MM-DDTHH:MM:SS
    lugar_expedicion: str
    emisor_rfc: str
    emisor_nombre: str
    registro_patronal: str
    receptor_rfc: str
    receptor_nombre: str
    receptor_cp: str
    curp: str
    nss: str
    fecha_ingreso: str
    antiguedad: str                 # P{n}W
    tipo_contrato: str
    tipo_jornada: str
    numero_empleado: str
    departamento: str
    puesto: str
    riesgo_puesto: str
    periodicidad: str
    clabe: str | None
    sbc: Decimal
    sdi: Decimal
    entidad: str
    fecha_pago: str
    fecha_inicial: str
    fecha_final: str
    dias_pagados: Decimal
    percepciones: list = field(default_factory=list)    # (tipo_sat, clave, concepto, gravado, exento, horas)
    deducciones: list = field(default_factory=list)     # (tipo_sat, clave, concepto, importe)
    subsidio_causado: Decimal = Decimal(0)
    tipo_nomina: str = "O"           # O ordinaria, E extraordinaria (aguinaldo, PTU)


def _dinero(cantidad):
    return f"{Decimal(cantidad):.2f}"


# El XSD de nómina 1.2 limita el atributo Clave a 15 caracteres ([^|]{3,15}).
# Las claves internas que pasan de 15 se abrevian aquí, a la vista, en vez de cortarlas.
CLAVES_CORTAS = {
    "HORAS_EXTRA_DOBLES": "HE_DOBLES",
    "HORAS_EXTRA_TRIPLES": "HE_TRIPLES",
    "PREMIO_PUNTUALIDAD": "PREM_PUNTUAL",
    "PREMIO_ASISTENCIA": "PREM_ASIST",
    "FESTIVO_TRABAJADO": "FESTIVO_TRAB",
    "PRIMA_VACACIONAL": "PRIMA_VAC",
    "FONDO_AHORRO_EMPRESA": "FONDO_AHO_EMP",
    "PENSION_ALIMENTICIA": "PENSION_ALIM",
    "PRESTAMO_EMPRESA": "PRESTAMO",
}


def _clave_cfdi(clave_interna):
    return CLAVES_CORTAS.get(clave_interna, clave_interna)


def armar_comprobante(d):
    """Paso 1. El orden de los nodos es el que exige el XSD (si se cambia, no valida)."""
    total_percepciones = sum((g + e for _, _, _, g, e, _ in d.percepciones), Decimal(0))
    total_gravado = sum((g for _, _, _, g, _, _ in d.percepciones), Decimal(0))
    total_exento = sum((e for _, _, _, _, e, _ in d.percepciones), Decimal(0))
    isr = sum((i for tipo, _, _, i in d.deducciones if tipo == "002"), Decimal(0))
    otras = sum((i for tipo, _, _, i in d.deducciones if tipo != "002"), Decimal(0))
    total_deducciones = isr + otras
    hay_otros_pagos = d.subsidio_causado > 0
    subtotal = total_percepciones                # + otros pagos (el subsidio va en 0.00)

    nsmap = {"cfdi": NS_CFDI, "nomina12": NS_NOMINA, "xsi": NS_XSI}
    raiz = etree.Element(f"{{{NS_CFDI}}}Comprobante", nsmap=nsmap)
    raiz.set(f"{{{NS_XSI}}}schemaLocation", UBICACION_ESQUEMAS)
    for nombre, valor in [("Version", "4.0"), ("Serie", d.serie), ("Folio", str(d.folio)), ("Fecha", d.fecha),
                          ("Sello", ""), ("NoCertificado", ""), ("Certificado", ""),
                          ("SubTotal", _dinero(subtotal))]:
        raiz.set(nombre, valor)
    if total_deducciones > 0:
        raiz.set("Descuento", _dinero(total_deducciones))
    for nombre, valor in [("Moneda", "MXN"), ("Total", _dinero(subtotal - total_deducciones)),
                          ("TipoDeComprobante", "N"), ("Exportacion", "01"), ("MetodoPago", "PUE"),
                          ("LugarExpedicion", d.lugar_expedicion)]:
        raiz.set(nombre, valor)

    etree.SubElement(raiz, f"{{{NS_CFDI}}}Emisor", Rfc=d.emisor_rfc, Nombre=d.emisor_nombre, RegimenFiscal="601")
    etree.SubElement(raiz, f"{{{NS_CFDI}}}Receptor", Rfc=d.receptor_rfc, Nombre=d.receptor_nombre,
                     DomicilioFiscalReceptor=d.receptor_cp, RegimenFiscalReceptor="605", UsoCFDI="CN01")
    conceptos = etree.SubElement(raiz, f"{{{NS_CFDI}}}Conceptos")
    concepto = etree.SubElement(conceptos, f"{{{NS_CFDI}}}Concepto", ClaveProdServ="84111505", Cantidad="1",
                                ClaveUnidad="ACT", Descripcion="Pago de nómina", ValorUnitario=_dinero(subtotal),
                                Importe=_dinero(subtotal))
    if total_deducciones > 0:
        concepto.set("Descuento", _dinero(total_deducciones))
    concepto.set("ObjetoImp", "01")

    complemento = etree.SubElement(raiz, f"{{{NS_CFDI}}}Complemento")
    nomina = etree.SubElement(complemento, f"{{{NS_NOMINA}}}Nomina", Version="1.2", TipoNomina=d.tipo_nomina,
                              FechaPago=d.fecha_pago, FechaInicialPago=d.fecha_inicial,
                              FechaFinalPago=d.fecha_final, NumDiasPagados=f"{Decimal(d.dias_pagados):.3f}",
                              TotalPercepciones=_dinero(total_percepciones))
    if total_deducciones > 0:
        nomina.set("TotalDeducciones", _dinero(total_deducciones))
    if hay_otros_pagos:
        nomina.set("TotalOtrosPagos", "0.00")
    etree.SubElement(nomina, f"{{{NS_NOMINA}}}Emisor", RegistroPatronal=d.registro_patronal)
    receptor = etree.SubElement(nomina, f"{{{NS_NOMINA}}}Receptor", Curp=d.curp, NumSeguridadSocial=d.nss,
                                FechaInicioRelLaboral=d.fecha_ingreso, Antigüedad=d.antiguedad,
                                TipoContrato=d.tipo_contrato, TipoJornada=d.tipo_jornada, TipoRegimen="02",
                                NumEmpleado=d.numero_empleado, Departamento=d.departamento, Puesto=d.puesto,
                                RiesgoPuesto=d.riesgo_puesto, PeriodicidadPago=d.periodicidad)
    if d.clabe:
        receptor.set("CuentaBancaria", d.clabe)      # con CLABE no va el atributo Banco (regla del SAT)
    receptor.set("SalarioBaseCotApor", _dinero(d.sbc))
    receptor.set("SalarioDiarioIntegrado", _dinero(d.sdi))
    receptor.set("ClaveEntFed", d.entidad)

    percepciones = etree.SubElement(nomina, f"{{{NS_NOMINA}}}Percepciones", TotalSueldos=_dinero(total_percepciones),
                                    TotalGravado=_dinero(total_gravado), TotalExento=_dinero(total_exento))
    for tipo, clave, nombre, gravado, exento, horas in d.percepciones:
        percepcion = etree.SubElement(percepciones, f"{{{NS_NOMINA}}}Percepcion", TipoPercepcion=tipo, Clave=_clave_cfdi(clave),
                                      Concepto=nombre, ImporteGravado=_dinero(gravado), ImporteExento=_dinero(exento))
        if horas:
            tipo_horas, cantidad = horas
            # El SAT pide en cuántos días se trabajaron; el checador no lo separa por día:
            # se estima con el máximo legal de 3 horas extra diarias (art. 66 LFT), redondeando hacia arriba.
            dias = max(1, math.ceil(cantidad / 3))
            etree.SubElement(percepcion, f"{{{NS_NOMINA}}}HorasExtra", Dias=str(dias),
                             TipoHoras=tipo_horas, HorasExtra=str(int(cantidad)), ImportePagado=_dinero(gravado + exento))
    if total_deducciones > 0:
        deducciones = etree.SubElement(nomina, f"{{{NS_NOMINA}}}Deducciones")
        if otras > 0:
            deducciones.set("TotalOtrasDeducciones", _dinero(otras))
        if isr > 0:
            deducciones.set("TotalImpuestosRetenidos", _dinero(isr))
        for tipo, clave, nombre, importe in d.deducciones:
            etree.SubElement(deducciones, f"{{{NS_NOMINA}}}Deduccion", TipoDeduccion=tipo, Clave=_clave_cfdi(clave),
                             Concepto=nombre, Importe=_dinero(importe))
    if hay_otros_pagos:
        otros = etree.SubElement(nomina, f"{{{NS_NOMINA}}}OtrosPagos")
        otro = etree.SubElement(otros, f"{{{NS_NOMINA}}}OtroPago", TipoOtroPago="002", Clave="SUBSIDIO_EMPLEO",
                                Concepto="Subsidio para el empleo", Importe="0.00")
        etree.SubElement(otro, f"{{{NS_NOMINA}}}SubsidioAlEmpleo", SubsidioCausado=_dinero(d.subsidio_causado))
    return etree.ElementTree(raiz)


def a_bytes(arbol):
    """XML final con la leyenda de prueba como comentario (los comentarios no entran en la cadena original)."""
    texto = etree.tostring(arbol, xml_declaration=True, encoding="UTF-8")
    declaracion, resto = texto.split(b"?>", 1)
    return declaracion + b"?>\n<!--" + LEYENDA_PRUEBA.encode("utf-8") + b"-->\n" + resto.lstrip()
