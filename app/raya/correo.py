"""
Correos: el recibo al trabajador (RF-REC-02) y el código para recuperar la contraseña.

Dos modos, y cada correo dice en cuál salió (se guarda en la tabla correo):

  PRUEBA  se "entrega" en un BUZÓN DE PRUEBAS: una carpeta por destinatario con archivos
          .eml que Outlook o Thunderbird abren con doble clic, idénticos a como llegarían.
          Es el modo por omisión: nadie real recibe nada.
  REAL    si raya.ini tiene la sección [correo], se envía por SMTP a un buzón de verdad.
          Aun así se guarda la copia .eml en el almacén, como evidencia de lo que se envió.

Por qué un correo a una dirección @*.example nunca sale "real": .example es un dominio
reservado (RFC 2606) que no existe; los empleados de la demostración lo usan. Para ver
esos correos en una bandeja real se configura 'redirigir_a' en raya.ini.
"""
import smtplib
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

from raya import ajustes

REMITENTE = "Nómina Teocintle <nomina@teocintle.example>"

_ESTILO = ("font-family:Segoe UI,Arial,sans-serif;color:#1F2937;max-width:560px;margin:auto;"
           "border:1px solid #E5E7EB")


def _plantilla(titulo, cuerpo_html, pie):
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
  <div style="background:#FFF6E5;padding:12px 24px;font-size:11px;color:#6B7280">{pie}</div>
</div></body></html>"""


def _pie():
    """El pie dice siempre qué tan "real" es el correo: así nadie lo confunde con uno oficial."""
    if ajustes.SMTP is None:
        return ("Correo SIMULADO generado por Raya (buzón de pruebas). Datos ficticios; documentos SIN VALIDEZ "
                "FISCAL.")
    return ("Correo REAL enviado por Raya desde un sistema de demostración. Datos ficticios; documentos SIN "
            "VALIDEZ FISCAL.")


def _encabezados(destinatario_nombre, destinatario_correo, asunto):
    mensaje = EmailMessage()
    mensaje["From"] = ajustes.SMTP["remitente"] if ajustes.SMTP and ajustes.SMTP["remitente"] else REMITENTE
    mensaje["To"] = f"{destinatario_nombre} <{destinatario_correo}>"
    mensaje["Subject"] = asunto
    mensaje["Date"] = formatdate(localtime=True)
    mensaje["Message-ID"] = make_msgid(domain="teocintle.example")
    return mensaje


def correo_de_recibo(trabajador, periodo, neto, uuid, pdf, xml, nombre_base):
    """El correo que acompaña a cada recibo: saludo, resumen del periodo, neto y adjuntos."""
    mensaje = _encabezados(trabajador["nombre"], trabajador["correo"],
                           f"Tu recibo de nómina del {periodo['inicio']} al {periodo['fin']}")
    primer_nombre = trabajador["nombre"].split()[0].title()
    texto = (f"Hola, {primer_nombre}:\n\nYa está disponible tu recibo de nómina del periodo "
             f"{periodo['inicio']} al {periodo['fin']}. Tu pago neto es de ${neto:,.2f} y se deposita "
             f"el {periodo['fecha_pago']}.\n\nAdjuntamos el PDF y el XML (folio fiscal {uuid}).\n\n"
             "Si algo no cuadra, responde este correo o acércate a Recursos Humanos.\n\nNómina Teocintle\n\n"
             + _pie())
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
        <p style="font-size:13px;color:#6B7280">Si algo no cuadra, responde este correo o acércate a Recursos Humanos.</p>""",
        _pie()), subtype="html")
    mensaje.add_attachment(pdf, maintype="application", subtype="pdf", filename=f"{nombre_base}.pdf")
    mensaje.add_attachment(xml, maintype="application", subtype="xml", filename=f"{nombre_base}.xml")
    return mensaje


def correo_de_codigo(nombre, destinatario, codigo, minutos):
    """
    Recuperación de contraseña: un código de 6 dígitos que vence. El correo no lleva
    la contraseña (nadie la conoce: solo existe su hash) ni un enlace: solo el código.
    """
    mensaje = _encabezados(nombre, destinatario, f"Tu código para restablecer la contraseña de Raya: {codigo}")
    mensaje.set_content(f"Hola, {nombre}:\n\nTu código es {codigo}. Vence en {minutos} minutos.\n\n"
                        "Si no lo pediste, ignora este correo: tu contraseña no ha cambiado.\n\n" + _pie())
    mensaje.add_alternative(_plantilla("Código para restablecer tu contraseña", f"""
        <p>Hola, {nombre}:</p>
        <p>Escribe este código en Raya para elegir una contraseña nueva:</p>
        <p style="font-size:32px;letter-spacing:8px;font-family:Consolas;font-weight:bold;color:#1E3A5F;
                  text-align:center;margin:20px 0">{codigo}</p>
        <p style="font-size:13px;color:#6B7280">Vence en {minutos} minutos. Si no lo pediste, ignora este correo:
        tu contraseña no ha cambiado.</p>""", _pie()), subtype="html")
    return mensaje


def entregar(mensaje, destinatario):
    """
    Envía o deposita el correo. Regresa (modo, bytes del .eml, a quién llegó de verdad).
      modo 'REAL'   salió por SMTP (al destinatario o a 'redirigir_a')
      modo 'PRUEBA' quedó en buzon_pruebas/<destinatario>/
    """
    datos = bytes(mensaje)
    if ajustes.SMTP is not None:
        real = ajustes.SMTP["redirigir_a"] or destinatario
        if not real.lower().endswith(".example"):
            _enviar_por_smtp(mensaje, real)
            return "REAL", datos, real
    carpeta = ajustes.BUZON_PRUEBAS / destinatario
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / (mensaje["Message-ID"].strip("<>").split("@")[0] + ".eml")).write_bytes(datos)
    return "PRUEBA", datos, destinatario


def _enviar_por_smtp(mensaje, a_quien):
    """SMTP con STARTTLS (puerto 587), como Gmail u Outlook con contraseña de aplicación."""
    configuracion = ajustes.SMTP
    with smtplib.SMTP(configuracion["servidor"], configuracion["puerto"], timeout=20) as servidor:
        servidor.starttls()
        if configuracion["usuario"]:
            servidor.login(configuracion["usuario"], configuracion["contrasena"])
        servidor.send_message(mensaje, to_addrs=[a_quien])
