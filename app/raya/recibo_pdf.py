"""
El recibo de nómina en PDF (RF-REC-01), con la identidad de la empresa (no la de Raya).

Lleva todo lo que el art. 101 LFT pide que el trabajador pueda ver (conceptos y
deducciones detallados) y lo que hace verificable al CFDI: UUID, sellos, números de
certificado y el código QR con la liga de verificación del SAT.
"""
import io
from decimal import Decimal

import qrcode
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from raya import ajustes

TIERRA = colors.HexColor("#6B3E26")
MAIZ = colors.HexColor("#E0A526")
MILPA = colors.HexColor("#3F6B3A")
CREMA = colors.HexColor("#FFF6E5")
TINTA = colors.HexColor("#1F2937")
GRIS = colors.HexColor("#6B7280")
LOGO = ajustes.RAIZ / "profesional" / "marca" / "logo_teocintle.png"

UNIDADES = ["", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce",
            "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte",
            "veintiuno", "veintidós", "veintitrés", "veinticuatro", "veinticinco", "veintiséis", "veintisiete",
            "veintiocho", "veintinueve"]
DECENAS = ["", "", "", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"]
CENTENAS = ["", "ciento", "doscientos", "trescientos", "cuatrocientos", "quinientos", "seiscientos",
            "setecientos", "ochocientos", "novecientos"]


def _menos_de_mil(n):
    """Un número de 0 a 999 en palabras. Cien es 'cien', pero 101 es 'ciento uno'."""
    if n == 0:
        return ""
    if n == 100:
        return "cien"
    centenas, resto = divmod(n, 100)
    partes = [CENTENAS[centenas]] if centenas else []
    if resto < 30:
        partes.append(UNIDADES[resto])
    else:
        decenas, unidades = divmod(resto, 10)
        partes.append(DECENAS[decenas] + (f" y {UNIDADES[unidades]}" if unidades else ""))
    return " ".join(p for p in partes if p)


def importe_con_letra(cantidad):
    """2859.14 -> 'DOS MIL OCHOCIENTOS CINCUENTA Y NUEVE PESOS 14/100 M.N.' (hasta millones)."""
    cantidad = Decimal(cantidad).quantize(Decimal("0.01"))
    pesos = int(cantidad)
    centavos = int((cantidad - pesos) * 100)
    millones, resto = divmod(pesos, 1_000_000)
    miles, unidades = divmod(resto, 1000)
    partes = []
    if millones:
        partes.append("un millón" if millones == 1 else f"{_menos_de_mil(millones)} millones")
    if miles:
        partes.append("mil" if miles == 1 else f"{_menos_de_mil(miles)} mil")
    if unidades or not partes:
        partes.append(_menos_de_mil(unidades) or "cero")
    texto = " ".join(partes).replace("uno mil", "un mil")
    if texto.endswith("uno"):
        texto = texto[:-3] + "un"                     # "veintiún pesos", "un peso"
    moneda = "peso" if pesos == 1 else "pesos"
    return f"{texto} {moneda} {centavos:02d}/100 M.N.".upper()


def generar(datos):
    """
    datos: diccionario armado por entrega.py con empresa, trabajador, periodo,
    percepciones, deducciones, totales y timbre. Regresa los bytes del PDF.
    """
    salida = io.BytesIO()
    hoja = canvas.Canvas(salida, pagesize=letter)
    ancho, alto = letter
    hoja.setTitle(f"Recibo de nómina {datos['serie_folio']} · {datos['trabajador']['nombre']}")
    hoja.setAuthor(datos["empresa"]["razon_social"])

    _marca_de_agua(hoja, ancho, alto)
    y = _encabezado(hoja, datos, ancho, alto)
    y = _trabajador(hoja, datos, ancho, y)
    y = _conceptos(hoja, datos, ancho, y)
    y = _totales(hoja, datos, ancho, y)
    _timbre(hoja, datos, ancho, y)
    _pie(hoja, ancho)
    hoja.showPage()
    hoja.save()
    return salida.getvalue()


def _marca_de_agua(hoja, ancho, alto):
    hoja.saveState()
    hoja.setFillColor(colors.Color(0.85, 0.2, 0.2, alpha=0.08))
    hoja.setFont("Helvetica-Bold", 54)
    hoja.translate(ancho / 2, alto / 2)
    hoja.rotate(35)
    hoja.drawCentredString(0, 0, "SIN VALIDEZ FISCAL")
    hoja.restoreState()


def _encabezado(hoja, datos, ancho, alto):
    empresa = datos["empresa"]
    hoja.setFillColor(CREMA)
    hoja.rect(0, alto - 34 * mm, ancho, 34 * mm, stroke=0, fill=1)
    hoja.setFillColor(TIERRA)
    hoja.rect(0, alto - 35 * mm, ancho, 1.2 * mm, stroke=0, fill=1)
    if LOGO.exists():
        hoja.drawImage(ImageReader(str(LOGO)), 12 * mm, alto - 29 * mm, width=62 * mm, height=17.7 * mm,
                       mask="auto")
    hoja.setFillColor(TINTA)
    hoja.setFont("Helvetica-Bold", 13)
    hoja.drawRightString(ancho - 12 * mm, alto - 13 * mm, "RECIBO DE NÓMINA")
    hoja.setFont("Helvetica", 8)
    lineas = [empresa["razon_social"], f"RFC {empresa['rfc']} · Régimen 601 General de Ley Personas Morales",
              f"Registro patronal IMSS {empresa['registro_patronal']} · Lugar de expedición {empresa['cp']}",
              f"CFDI {datos['serie_folio']} · Emitido {datos['fecha_emision']}"]
    for i, linea in enumerate(lineas):
        hoja.drawRightString(ancho - 12 * mm, alto - (18 + 4 * i) * mm, linea)
    return alto - 41 * mm


def _caja(hoja, x, y, ancho, alto, titulo):
    hoja.setStrokeColor(colors.HexColor("#D1D5DB"))
    hoja.setLineWidth(0.6)
    hoja.rect(x, y - alto, ancho, alto, stroke=1, fill=0)
    hoja.setFillColor(TIERRA)
    hoja.rect(x, y - 5.5 * mm, ancho, 5.5 * mm, stroke=0, fill=1)
    hoja.setFillColor(colors.white)
    hoja.setFont("Helvetica-Bold", 8.5)
    hoja.drawString(x + 2.5 * mm, y - 4 * mm, titulo)


def _par(hoja, x, y, etiqueta, valor):
    hoja.setFillColor(GRIS)
    hoja.setFont("Helvetica", 6.8)
    hoja.drawString(x, y, etiqueta.upper())
    hoja.setFillColor(TINTA)
    hoja.setFont("Helvetica-Bold", 8.3)
    hoja.drawString(x, y - 3.6 * mm, str(valor))


def _trabajador(hoja, datos, ancho, y):
    t, p = datos["trabajador"], datos["periodo"]
    x0, ancho_caja = 12 * mm, ancho - 24 * mm
    _caja(hoja, x0, y, ancho_caja, 31 * mm, "DATOS DEL TRABAJADOR Y DEL PERIODO")
    columnas = [x0 + 3 * mm, x0 + 65 * mm, x0 + 112 * mm, x0 + 152 * mm]
    filas = [
        [("Nombre", t["nombre"]), ("No. de empleado", t["numero"]), ("RFC", t["rfc"]), ("CURP", t["curp"])],
        [("Puesto", t["puesto"]), ("Área", t["area"]), ("NSS", t["nss"]), ("Ingreso", t["fecha_ingreso"])],
        [("Periodo", f"{p['inicio']} al {p['fin']}"), ("Fecha de pago", p["fecha_pago"]),
         ("Días pagados", p["dias"]), ("Salario diario / SDI", f"{t['salario_diario']} / {t['sdi']}")],
    ]
    for i, fila in enumerate(filas):
        for columna, (etiqueta, valor) in zip(columnas, fila):
            _par(hoja, columna, y - (10 + 8 * i) * mm, etiqueta, valor)
    return y - 35 * mm


def _conceptos(hoja, datos, ancho, y):
    x0 = 12 * mm
    mitad = (ancho - 24 * mm - 4 * mm) / 2
    renglones = max(len(datos["percepciones"]), len(datos["deducciones"]), 4)
    alto = (11 + 5 * renglones) * mm
    _caja(hoja, x0, y, mitad, alto, "PERCEPCIONES")
    _caja(hoja, x0 + mitad + 4 * mm, y, mitad, alto, "DEDUCCIONES")
    hoja.setFont("Helvetica", 6.8)
    hoja.setFillColor(GRIS)
    hoja.drawString(x0 + 2.5 * mm, y - 9 * mm, "CONCEPTO")
    hoja.drawRightString(x0 + mitad - 30 * mm, y - 9 * mm, "GRAVADO")
    hoja.drawRightString(x0 + mitad - 16 * mm, y - 9 * mm, "EXENTO")
    hoja.drawRightString(x0 + mitad - 2.5 * mm, y - 9 * mm, "IMPORTE")
    hoja.drawString(x0 + mitad + 6.5 * mm, y - 9 * mm, "CONCEPTO")
    hoja.drawRightString(x0 + 2 * mitad + 1.5 * mm, y - 9 * mm, "IMPORTE")
    hoja.setFillColor(TINTA)
    for i, (clave_sat, nombre, gravado, exento) in enumerate(datos["percepciones"]):
        renglon = y - (14 + 5 * i) * mm
        hoja.setFont("Helvetica", 7.8)
        hoja.drawString(x0 + 2.5 * mm, renglon, f"{clave_sat}  {nombre}"[:42])
        hoja.drawRightString(x0 + mitad - 30 * mm, renglon, f"{gravado:,.2f}")
        hoja.drawRightString(x0 + mitad - 16 * mm, renglon, f"{exento:,.2f}")
        hoja.drawRightString(x0 + mitad - 2.5 * mm, renglon, f"{gravado + exento:,.2f}")
    for i, (clave_sat, nombre, importe) in enumerate(datos["deducciones"]):
        renglon = y - (14 + 5 * i) * mm
        hoja.drawString(x0 + mitad + 6.5 * mm, renglon, f"{clave_sat}  {nombre}"[:48])
        hoja.drawRightString(x0 + 2 * mitad + 1.5 * mm, renglon, f"{importe:,.2f}")
    return y - alto - 4 * mm


def _totales(hoja, datos, ancho, y):
    x0 = 12 * mm
    ancho_caja = ancho - 24 * mm
    hoja.setFillColor(CREMA)
    hoja.rect(x0, y - 21 * mm, ancho_caja, 21 * mm, stroke=0, fill=1)
    _par(hoja, x0 + 3 * mm, y - 6 * mm, "Total percepciones", f"$ {datos['total_percepciones']:,.2f}")
    _par(hoja, x0 + 48 * mm, y - 6 * mm, "Total deducciones", f"$ {datos['total_deducciones']:,.2f}")
    _par(hoja, x0 + 93 * mm, y - 6 * mm, "Forma de pago", datos["forma_pago"])
    hoja.setFillColor(TIERRA)
    hoja.setFont("Helvetica-Bold", 15)
    hoja.drawRightString(x0 + ancho_caja - 3 * mm, y - 9.5 * mm, f"NETO  $ {datos['neto']:,.2f}")
    hoja.setFillColor(TINTA)
    hoja.setFont("Helvetica-Oblique", 7.8)
    hoja.drawString(x0 + 3 * mm, y - 17.5 * mm, f"Son: {importe_con_letra(datos['neto'])}")
    return y - 25 * mm


def _timbre(hoja, datos, ancho, y):
    """Bloque fiscal: lo que permite comprobar que el CFDI existe y nadie lo alteró."""
    x0 = 12 * mm
    timbre = datos["timbre"]
    qr = qrcode.make(timbre["url_verificacion"], box_size=4, border=1)
    imagen = io.BytesIO()
    qr.save(imagen, format="PNG")
    hoja.drawImage(ImageReader(io.BytesIO(imagen.getvalue())), x0, y - 34 * mm, width=33 * mm, height=33 * mm)
    x = x0 + 37 * mm
    _par(hoja, x, y - 3 * mm, "Folio fiscal (UUID)", timbre["uuid"])
    _par(hoja, x + 82 * mm, y - 3 * mm, "Fecha de timbrado", timbre["fecha"])
    _par(hoja, x, y - 11 * mm, "No. certificado emisor", timbre["certificado_emisor"])
    _par(hoja, x + 82 * mm, y - 11 * mm, "No. certificado SAT", timbre["certificado_sat"])
    hoja.setFont("Courier", 5.4)
    hoja.setFillColor(GRIS)
    renglon = y - 19.5 * mm
    for titulo, texto in [("Sello digital del CFDI:", timbre["sello_cfd"]), ("Sello del SAT:", timbre["sello_sat"])]:
        hoja.setFont("Helvetica-Bold", 6.3)
        hoja.drawString(x, renglon, titulo)
        hoja.setFont("Courier", 5.4)
        for inicio in range(0, min(len(texto), 360), 120):
            renglon -= 2.6 * mm
            hoja.drawString(x, renglon, texto[inicio:inicio + 120])
        renglon -= 3.2 * mm


def _pie(hoja, ancho):
    hoja.setFont("Helvetica", 6.8)
    hoja.setFillColor(GRIS)
    hoja.drawString(12 * mm, 13 * mm, "Este documento es la representación impresa de un CFDI de PRUEBA timbrado por un "
                                      "PAC SIMULADO. SIN VALIDEZ FISCAL. Datos ficticios con fines escolares.")
    hoja.drawString(12 * mm, 9.5 * mm, "Generado con Raya · lo justo, a tiempo")
