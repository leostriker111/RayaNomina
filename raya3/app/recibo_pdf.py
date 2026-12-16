"""
El recibo de nómina en PDF: una hoja carta por cada pago.

Este archivo no consulta la base: recibe lo que ya leyó datos.py (el encabezado y los
renglones del pago) y solo lo dibuja. Así, si cambia el diseño del recibo, no se toca
ninguna consulta, y si cambia una consulta, no se toca el dibujo.

Se dibuja con reportlab "a mano": cada texto en su coordenada, medida en milímetros desde
la esquina INFERIOR izquierda de la hoja (así mide reportlab: hacia arriba crece la y).
En blanco y negro, para que se imprima bien en cualquier impresora.
"""
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

EMPRESA = "Teocintle Panadería"
ANCHO, ALTO = LETTER
MARGEN = 18 * mm
GRIS = (0.85, 0.85, 0.85)


def dinero(valor):
    """1234.5 -> '$1,234.50'"""
    return f"${valor:,.2f}"


def fecha(valor):
    return f"{valor:%d/%m/%Y}" if valor else ""


def escribir_recibos(ruta, pagos):
    """
    Escribe en `ruta` un PDF con una hoja por pago.
    `pagos` es una lista de parejas (encabezado, renglones):
      encabezado  el diccionario de datos.encabezado_del_recibo
      renglones   la lista de datos.detalle_de (tipo, nombre, importe, importe_exento, explicacion)
    """
    hoja = canvas.Canvas(str(ruta), pagesize=LETTER)
    hoja.setTitle(f"Recibos de nómina - {EMPRESA}")
    hoja.setAuthor(EMPRESA)
    for encabezado, renglones in pagos:
        _dibujar_recibo(hoja, encabezado, renglones)
        hoja.showPage()          # termina la hoja; lo que siga va en una nueva
    hoja.save()


def _dibujar_recibo(hoja, e, renglones):
    y = ALTO - MARGEN

    # --- 1. Título: la empresa a la izquierda, la semana a la derecha ----------------
    hoja.setFont("Helvetica-Bold", 16)
    hoja.drawString(MARGEN, y - 4 * mm, EMPRESA)
    hoja.setFont("Helvetica", 10)
    hoja.drawString(MARGEN, y - 10 * mm, "Recibo de nómina semanal")
    hoja.setFont("Helvetica-Bold", 11)
    hoja.drawRightString(ANCHO - MARGEN, y - 4 * mm, f"Semana {e['numero']} de {e['anio']}")
    hoja.setFont("Helvetica", 9)
    hoja.drawRightString(ANCHO - MARGEN, y - 9 * mm, f"del {fecha(e['fecha_inicio'])} al {fecha(e['fecha_fin'])}")
    hoja.drawRightString(ANCHO - MARGEN, y - 13.5 * mm, f"Fecha de pago: {fecha(e['fecha_pago'])}")
    y -= 18 * mm
    hoja.line(MARGEN, y, ANCHO - MARGEN, y)

    # --- 2. Datos del empleado, en dos columnas -------------------------------------
    clabe = f"CLABE terminación {e['clabe'][-4:]}" if e["clabe"] else ""
    izquierda = [("Empleado", f"{e['numero_empleado']}  {e['nombre_completo']}"),
                 ("RFC", e["rfc"] or ""), ("CURP", e["curp"] or ""), ("NSS", e["nss"] or ""),
                 ("Forma de pago", f"{(e['forma_pago'] or '').capitalize()}  {clabe}".strip())]
    derecha = [("Puesto", e["puesto"] or ""), ("Área", e["area"] or ""),
               ("Salario diario", dinero(e["salario_diario"])),
               ("Salario base de cotización", dinero(e["sbc"])),
               ("Días pagados", f"{e['dias_pagados']:.4f}")]
    y -= 6 * mm
    mitad = ANCHO / 2
    for (etiqueta_i, valor_i), (etiqueta_d, valor_d) in zip(izquierda, derecha):
        hoja.setFont("Helvetica", 8)
        hoja.drawString(MARGEN, y, etiqueta_i)
        hoja.drawString(mitad + 4 * mm, y, etiqueta_d)
        hoja.setFont("Helvetica-Bold", 9)
        hoja.drawString(MARGEN + 30 * mm, y, valor_i)
        hoja.drawString(mitad + 46 * mm, y, valor_d)
        y -= 5 * mm
    y -= 2 * mm

    # --- 3. Percepciones y deducciones, lado a lado ----------------------------------
    percepciones = [r for r in renglones if r["tipo"] == "PERCEPCION"]
    deducciones = [r for r in renglones if r["tipo"] == "DEDUCCION"]
    ancho_columna = (ANCHO - 2 * MARGEN - 6 * mm) / 2
    x_percepciones = MARGEN
    x_deducciones = MARGEN + ancho_columna + 6 * mm

    hoja.setFillColorRGB(*GRIS)
    hoja.rect(x_percepciones, y - 6 * mm, ancho_columna, 6 * mm, stroke=0, fill=1)
    hoja.rect(x_deducciones, y - 6 * mm, ancho_columna, 6 * mm, stroke=0, fill=1)
    hoja.setFillColorRGB(0, 0, 0)
    hoja.setFont("Helvetica-Bold", 9)
    hoja.drawString(x_percepciones + 2 * mm, y - 4.2 * mm, "PERCEPCIONES")
    hoja.drawString(x_deducciones + 2 * mm, y - 4.2 * mm, "DEDUCCIONES")
    y -= 11 * mm

    hoja.setFont("Helvetica", 9)
    for i in range(max(len(percepciones), len(deducciones))):
        if i < len(percepciones):
            hoja.drawString(x_percepciones + 2 * mm, y, percepciones[i]["nombre"])
            hoja.drawRightString(x_percepciones + ancho_columna - 2 * mm, y, dinero(percepciones[i]["importe"]))
        if i < len(deducciones):
            hoja.drawString(x_deducciones + 2 * mm, y, deducciones[i]["nombre"])
            hoja.drawRightString(x_deducciones + ancho_columna - 2 * mm, y, dinero(deducciones[i]["importe"]))
        y -= 5 * mm

    hoja.line(x_percepciones, y + 2 * mm, x_percepciones + ancho_columna, y + 2 * mm)
    hoja.line(x_deducciones, y + 2 * mm, x_deducciones + ancho_columna, y + 2 * mm)
    hoja.setFont("Helvetica-Bold", 9)
    hoja.drawString(x_percepciones + 2 * mm, y - 2 * mm, "Total percepciones")
    hoja.drawRightString(x_percepciones + ancho_columna - 2 * mm, y - 2 * mm, dinero(e["total_percepciones"]))
    hoja.drawString(x_deducciones + 2 * mm, y - 2 * mm, "Total deducciones")
    hoja.drawRightString(x_deducciones + ancho_columna - 2 * mm, y - 2 * mm, dinero(e["total_deducciones"]))
    y -= 10 * mm

    # --- 4. Neto a pagar, en un recuadro ---------------------------------------------
    hoja.rect(x_deducciones, y - 8 * mm, ancho_columna, 11 * mm)
    hoja.setFont("Helvetica-Bold", 12)
    hoja.drawString(x_deducciones + 3 * mm, y - 4 * mm, "NETO A PAGAR")
    hoja.drawRightString(x_deducciones + ancho_columna - 3 * mm, y - 4 * mm, dinero(e["neto"]))
    y -= 18 * mm

    # --- 5. De dónde sale cada renglón: la explicación que guardó el cálculo --------
    hoja.setFont("Helvetica-Bold", 9)
    hoja.drawString(MARGEN, y, "Cómo se calculó cada renglón")
    y -= 5 * mm
    for r in renglones:
        # Las prestaciones ya traen su nombre en la explicación; no se repite
        texto = r["explicacion"] if r["explicacion"].startswith(r["nombre"]) else f"{r['nombre']}: {r['explicacion']}"
        texto = texto.replace("−", "-")      # el signo menos largo no existe en Helvetica
        for linea in simpleSplit(texto, "Helvetica", 8, ANCHO - 2 * MARGEN):
            hoja.setFont("Helvetica", 8)
            hoja.drawString(MARGEN, y, linea)
            y -= 4 * mm
        y -= 1 * mm

    # --- 6. Pie: firma y estado de la semana -----------------------------------------
    y_firma = MARGEN + 22 * mm
    hoja.line(mitad - 40 * mm, y_firma, mitad + 40 * mm, y_firma)
    hoja.setFont("Helvetica", 9)
    hoja.drawCentredString(mitad, y_firma - 4.5 * mm, e["nombre_completo"])
    hoja.drawCentredString(mitad, y_firma - 9 * mm, "Recibí de conformidad")
    hoja.setFont("Helvetica-Oblique", 7.5)
    estado = ("Semana pagada." if e["estado"] == "PAGADO"
              else "Semana calculada, TODAVÍA NO PAGADA: este recibo es una vista previa.")
    hoja.drawString(MARGEN, MARGEN, f"{estado}  Recibo interno, sin timbrar. Pago {e['id_pago']}.")
    hoja.drawRightString(ANCHO - MARGEN, MARGEN, "Raya 3.0")
