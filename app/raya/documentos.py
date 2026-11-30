"""
Los archivos que salen de Raya. Ninguno se guarda en la base: se pueden volver a generar
en cualquier momento a partir de los datos (la base solo guarda el UUID del timbre).

  * recibo_pdf()       el recibo de un empleado          salidas/recibos/AAAA-SS/E0001.pdf
  * archivo_banco()    las transferencias de la semana   salidas/banco/AAAA-SS_<banco>.csv
  * correo al buzón    un .eml por recibo (no se envía)  salidas/buzon/
"""
import csv
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from raya import bd, config, consultas
from raya.empleados import banco_de

TINTA = HexColor("#231F1C")
TINTA_SUAVE = HexColor("#6A6058")
COSTURA = HexColor("#E3DCD0")
LADRILLO = HexColor("#9A3B26")


def pesos(cantidad):
    return f"${cantidad:,.2f}"


def dejar_correo_en_buzon(para, asunto, texto, adjunto=None):
    """Escribe el correo como archivo .eml (se abre con Outlook o Thunderbird)."""
    config.BUZON.mkdir(parents=True, exist_ok=True)
    mensaje = EmailMessage()
    mensaje["From"] = "nomina@teocintle.example"
    mensaje["To"] = para
    mensaje["Subject"] = asunto
    mensaje.set_content(texto)
    if adjunto:
        mensaje.add_attachment(Path(adjunto).read_bytes(), maintype="application", subtype="pdf",
                               filename=Path(adjunto).name)
    nombre = f"{datetime.now():%Y%m%d-%H%M%S-%f}_{para.split('@')[0]}.eml"
    destino = config.BUZON / nombre
    destino.write_bytes(bytes(mensaje))
    return destino


def recibo_pdf(id_recibo):
    """Dibuja el recibo en una hoja carta. Regresa la ruta del PDF."""
    r = bd.consultar_uno(consultas.RECIBO_COMPLETO, {"id_recibo": id_recibo})
    renglones = bd.consultar(consultas.RENGLONES_DEL_RECIBO, {"id_recibo": id_recibo})
    carpeta = config.RECIBOS_PDF / f"{r['anio']}-{r['numero']:02d}"
    carpeta.mkdir(parents=True, exist_ok=True)
    destino = carpeta / f"{r['numero_empleado']}.pdf"

    hoja = canvas.Canvas(str(destino), pagesize=LETTER)
    hoja.setTitle(f"Recibo {r['numero_empleado']} semana {r['numero']}/{r['anio']}")
    ancho, alto = LETTER
    izq, der = 20 * mm, ancho - 20 * mm
    y = alto - 22 * mm

    hoja.setFillColor(TINTA)
    hoja.setFont("Helvetica-Bold", 15)
    hoja.drawString(izq, y, config.NOMBRE_EMPRESA)
    hoja.setFont("Helvetica", 9)
    hoja.setFillColor(TINTA_SUAVE)
    hoja.drawRightString(der, y, f"RFC {config.RFC_EMPRESA} · Registro patronal {config.REGISTRO_PATRONAL}")
    y -= 8 * mm
    hoja.setFillColor(LADRILLO)
    hoja.setFont("Helvetica-Bold", 11)
    hoja.drawString(izq, y, f"Recibo de nómina · semana {r['numero']} de {r['anio']}")
    hoja.setFillColor(TINTA_SUAVE)
    hoja.setFont("Helvetica", 9)
    hoja.drawRightString(der, y, f"del {r['fecha_inicio']:%d/%m/%Y} al {r['fecha_fin']:%d/%m/%Y} · pago {r['fecha_pago']:%d/%m/%Y}")
    y -= 4 * mm
    hoja.setStrokeColor(COSTURA)
    hoja.line(izq, y, der, y)

    y -= 7 * mm
    datos = [("Empleado", f"{r['numero_empleado']}  {r['empleado']}"), ("Puesto", f"{r['puesto']} · {r['area']}"),
             ("RFC", r["rfc"]), ("CURP", r["curp"]), ("NSS", r["nss"]),
             ("Días pagados", f"{r['dias_pagados']:.4f}"), ("Salario diario", pesos(r["salario_diario"])),
             ("SBC", pesos(r["sbc"]))]
    for i, (etiqueta, valor) in enumerate(datos):
        x = izq if i % 2 == 0 else izq + 88 * mm
        hoja.setFont("Helvetica", 8)
        hoja.setFillColor(TINTA_SUAVE)
        hoja.drawString(x, y, etiqueta)
        hoja.setFont("Helvetica", 10)
        hoja.setFillColor(TINTA)
        hoja.drawString(x + 26 * mm, y, str(valor))
        if i % 2 == 1:
            y -= 5.5 * mm

    for tipo, titulo in (("PERCEPCION", "Percepciones"), ("DEDUCCION", "Deducciones")):
        y -= 6 * mm
        hoja.setFont("Helvetica-Bold", 10)
        hoja.setFillColor(TINTA)
        hoja.drawString(izq, y, titulo)
        hoja.setFont("Helvetica", 8)
        hoja.setFillColor(TINTA_SUAVE)
        hoja.drawRightString(der - 30 * mm, y, "Exento" if tipo == "PERCEPCION" else "")
        hoja.drawRightString(der, y, "Importe")
        y -= 2 * mm
        hoja.line(izq, y, der, y)
        for g in [x for x in renglones if x["tipo"] == tipo]:
            y -= 5 * mm
            hoja.setFont("Helvetica", 9.5)
            hoja.setFillColor(TINTA)
            hoja.drawString(izq, y, f"{g['clave_sat']}  {g['nombre']}")
            if tipo == "PERCEPCION" and g["importe_exento"]:
                hoja.drawRightString(der - 30 * mm, y, pesos(g["importe_exento"]))
            hoja.drawRightString(der, y, pesos(g["importe"]))
            y -= 3.8 * mm
            hoja.setFont("Helvetica", 7)
            hoja.setFillColor(TINTA_SUAVE)
            hoja.drawString(izq + 8 * mm, y, g["detalle"][:150])

    y -= 8 * mm
    hoja.line(izq, y + 4 * mm, der, y + 4 * mm)
    hoja.setFont("Helvetica", 10)
    hoja.setFillColor(TINTA)
    hoja.drawString(izq, y, "Percepciones")
    hoja.drawRightString(der, y, pesos(r["total_percepciones"]))
    y -= 5 * mm
    hoja.drawString(izq, y, "Deducciones")
    hoja.drawRightString(der, y, "-" + pesos(r["total_deducciones"]))
    y -= 7 * mm
    hoja.setFont("Helvetica-Bold", 13)
    hoja.drawString(izq, y, "Neto a pagar")
    hoja.drawRightString(der, y, pesos(r["neto"]))

    y -= 12 * mm
    hoja.setFont("Helvetica", 8)
    hoja.setFillColor(TINTA_SUAVE)
    forma = "Transferencia a la CLABE ****" + r["clabe"][-4:] if r["forma_pago"] == "TRANSFERENCIA" else "Efectivo"
    hoja.drawString(izq, y, f"Forma de pago: {forma}")
    y -= 4.5 * mm
    timbre = f"UUID {r['uuid_timbre']}" if r["uuid_timbre"] else "Recibo sin timbrar (semana no pagada)"
    hoja.drawString(izq, y, timbre + " · Timbrado simulado: este recibo NO tiene validez fiscal.")
    hoja.showPage()
    hoja.save()
    return destino


def archivo_banco(id_periodo):
    """
    Un archivo por banco con las transferencias de la semana (CLABE, nombre, importe) y uno de
    efectivo para pagar en sobre. Formato CSV sencillo: cada banco tiene el suyo en la vida
    real, aquí se deja uno común para no depender de ninguno.
    """
    semana = bd.consultar_uno(consultas.SEMANA_POR_ID, {"id_periodo": id_periodo})
    recibos = bd.consultar(consultas.RECIBOS_DE_LA_SEMANA, {"id_periodo": id_periodo})
    grupos = {}
    for r in recibos:
        if r["neto"] <= 0:
            continue
        grupos.setdefault(banco_de(r["clabe"] if r["forma_pago"] == "TRANSFERENCIA" else None), []).append(r)
    config.ARCHIVOS_BANCO.mkdir(parents=True, exist_ok=True)
    archivos = []
    for banco, lista in grupos.items():
        destino = config.ARCHIVOS_BANCO / f"{semana['anio']}-{semana['numero']:02d}_{banco.replace(' ', '_')}.csv"
        with open(destino, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["numero_empleado", "nombre", "clabe", "importe", "referencia"])
            for r in lista:
                w.writerow([r["numero_empleado"], r["empleado"], r["clabe"] or "", f"{r['neto']:.2f}",
                            f"NOMINA S{semana['numero']:02d}-{semana['anio']}"])
            w.writerow(["", "TOTAL", "", f"{sum(r['neto'] for r in lista):.2f}", f"{len(lista)} pagos"])
        archivos.append(destino)
    return archivos


def entregar_semana(id_periodo):
    """Después de pagar: PDF de cada recibo, archivos del banco y un correo por empleado."""
    semana = bd.consultar_uno(consultas.SEMANA_POR_ID, {"id_periodo": id_periodo})
    for r in bd.consultar(consultas.RECIBOS_DE_LA_SEMANA, {"id_periodo": id_periodo}):
        pdf = recibo_pdf(r["id_recibo"])
        dejar_correo_en_buzon(r["correo"], f"Su recibo de nómina de la semana {semana['numero']}",
                              f"Hola:\n\nAdjuntamos su recibo de la semana {semana['numero']} de {semana['anio']}. "
                              f"Neto: {pesos(r['neto'])}.\n\nTeocintle Panadería · Recursos Humanos", pdf)
    archivo_banco(id_periodo)
    return config.RECIBOS_PDF / f"{semana['anio']}-{semana['numero']:02d}"
