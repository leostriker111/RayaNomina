"""
Correos al trabajador (RF-REC-02 y RF-PAG-01).

En vez de mandarlos por internet, se "entregan" en un BUZÓN DE PRUEBAS: una
carpeta por destinatario con archivos .eml, que Outlook o Thunderbird abren con
doble clic y se ven exactamente como llegarían. Así nadie real recibe nada y el
correo se puede revisar. Para producción solo cambia la función entregar():
en lugar de escribir el archivo, se le pasa el mensaje a un servidor SMTP.
"""
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

from raya import ajustes

REMITENTE = "Nómina Teocintle <nomina@teocintle.example>"

_ESTILO = ("font-family:Segoe UI,Arial,sans-serif;color:#1F2937;max-width:560px;margin:auto;"
           "border:1px solid #E5E7EB")


def _plantilla(titulo, cuerpo_html):
    return f"""<html><body style="margin:0;background:#F5F6F7">
<div style="{_ESTILO};background:#FFFFFF">
  <div style="background:#6B3E26;padding:16px 24px">
    <span style="color:#E0A526;font-family:Georgia,serif;font-size:22px;font-weight:bold">Teocintle</span>
    <span style="color:#FFF6E5;font-size:12px;letter-spacing:2px;margin-left:8px">PANADERÍA</span>
  </div>
  <div style="padding:24px">
    <h2 style="margin:0 0 12px 0;font-size:18px;color:#6B3E26">{titulo}</h2>
    {cuerpo_html}
  </div>
  <div style="background:#FFF6E5;padding:12px 24px;font-size:11px;color:#6B7280">
    Este correo lo generó Raya para un proyecto escolar. Datos ficticios; documentos SIN VALIDEZ FISCAL.
  </div>
</div></body></html>"""


def correo_de_recibo(trabajador, periodo, neto, uuid, pdf, xml, nombre_base):
    """El correo que acompaña a cada recibo: saludo, resumen del periodo, neto y adjuntos."""
    mensaje = EmailMessage()
    mensaje["From"] = REMITENTE
    mensaje["To"] = f"{trabajador['nombre']} <{trabajador['correo']}>"
    mensaje["Subject"] = f"Tu recibo de nómina del {periodo['inicio']} al {periodo['fin']}"
    mensaje["Date"] = formatdate(localtime=True)
    mensaje["Message-ID"] = make_msgid(domain="teocintle.example")
    primer_nombre = trabajador["nombre"].split()[0].title()
    texto = (f"Hola, {primer_nombre}:\n\nYa está disponible tu recibo de nómina del periodo "
             f"{periodo['inicio']} al {periodo['fin']}. Tu pago neto es de ${neto:,.2f} y se deposita "
             f"el {periodo['fecha_pago']}.\n\nAdjuntamos el PDF y el XML (folio fiscal {uuid}).\n\n"
             "Si algo no cuadra, responde este correo o acércate a Recursos Humanos.\n\nNómina Teocintle")
    mensaje.set_content(texto)
    mensaje.add_alternative(_plantilla("Tu recibo de nómina está listo", f"""
        <p>Hola, {primer_nombre}:</p>
        <p>Ya está disponible tu recibo del periodo <b>{periodo['inicio']}</b> al <b>{periodo['fin']}</b>.</p>
        <table style="width:100%;border-collapse:collapse;margin:16px 0">
          <tr><td style="padding:8px;border-bottom:1px solid #E5E7EB">Fecha de pago</td>
              <td style="padding:8px;border-bottom:1px solid #E5E7EB;text-align:right">{periodo['fecha_pago']}</td></tr>
          <tr><td style="padding:8px;border-bottom:1px solid #E5E7EB">Folio fiscal</td>
              <td style="padding:8px;border-bottom:1px solid #E5E7EB;text-align:right;font-family:Consolas;font-size:11px">{uuid}</td></tr>
          <tr><td style="padding:8px;font-weight:bold">Pago neto</td>
              <td style="padding:8px;text-align:right;font-weight:bold;font-size:18px;color:#3F6B3A">${neto:,.2f}</td></tr>
        </table>
        <p>Adjuntamos tu recibo en PDF y el archivo XML, que es el comprobante fiscal.</p>
        <p style="font-size:13px;color:#6B7280">Si algo no cuadra, responde este correo o acércate a Recursos Humanos.</p>"""),
        subtype="html")
    mensaje.add_attachment(pdf, maintype="application", subtype="pdf", filename=f"{nombre_base}.pdf")
    mensaje.add_attachment(xml, maintype="application", subtype="xml", filename=f"{nombre_base}.xml")
    return mensaje


def correo_forma_de_pago(trabajador, empresa):
    """
    RF-PAG-01 · art. 101 LFT: el patrón NO puede imponer el banco. El trabajador
    elige banco y cuenta (o efectivo) y su respuesta queda como evidencia.
    """
    mensaje = EmailMessage()
    mensaje["From"] = REMITENTE
    mensaje["To"] = f"{trabajador['nombre']} <{trabajador['correo']}>"
    mensaje["Subject"] = "Elige cómo quieres recibir tu sueldo"
    mensaje["Date"] = formatdate(localtime=True)
    mensaje["Message-ID"] = make_msgid(domain="teocintle.example")
    primer_nombre = trabajador["nombre"].split()[0].title()
    mensaje.set_content(
        f"Hola, {primer_nombre}:\n\nBienvenido(a) a {empresa}. Por ley, tú eliges cómo recibir tu sueldo. "
        "Responde este correo con UNA opción:\n\n  A) Transferencia: banco, CLABE (18 dígitos) y nombre del titular\n"
        "  B) Efectivo o cheque\n\nLa empresa no puede obligarte a usar un banco en particular (art. 101 de la "
        "Ley Federal del Trabajo) y cubre cualquier comisión.\n\nRecursos Humanos")
    mensaje.add_alternative(_plantilla("Elige cómo recibir tu sueldo", f"""
        <p>Hola, {primer_nombre}: ¡bienvenido(a)!</p>
        <p>Por ley, <b>tú eliges</b> cómo recibir tu sueldo. Responde este correo con una opción:</p>
        <ol><li><b>Transferencia</b>: banco, CLABE de 18 dígitos y nombre del titular.</li>
            <li><b>Efectivo o cheque</b>.</li></ol>
        <p style="font-size:13px;color:#6B7280">La empresa no puede obligarte a usar un banco en particular
        (art. 101 de la Ley Federal del Trabajo) y paga las comisiones que se generen.</p>"""), subtype="html")
    return mensaje


def entregar(mensaje, destinatario):
    """Deja el correo en buzon_pruebas/<destinatario>/ y regresa (ruta, bytes)."""
    carpeta = ajustes.BUZON_PRUEBAS / destinatario
    carpeta.mkdir(parents=True, exist_ok=True)
    datos = bytes(mensaje)
    ruta = carpeta / (mensaje["Message-ID"].strip("<>").split("@")[0] + ".eml")
    ruta.write_bytes(datos)
    return ruta, datos
