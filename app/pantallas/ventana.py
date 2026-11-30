"""
La ventana de Raya: primero el inicio de sesión; después la barra lateral con las
pantallas que permite el rol, y a la derecha la pantalla elegida.
"""
import tkinter

import customtkinter as ctk

from pantallas import estilo
from pantallas.p_consultas import PantallaConsultas
from pantallas.p_empleados import PantallaEmpleados
from pantallas.p_incidencias import PantallaIncidencias
from pantallas.p_inicio import PantallaInicio
from pantallas.p_nomina import PantallaNomina
from pantallas.p_recibos import PantallaMisRecibos
from raya import config, seguridad

# (permiso que se necesita, texto del menú, clase de la pantalla)
MENU = [
    ("inicio", "Inicio", PantallaInicio),
    ("empleados", "Empleados", PantallaEmpleados),
    ("incidencias", "Incidencias", PantallaIncidencias),
    ("nomina", "Nómina semanal", PantallaNomina),
    ("mis_recibos", "Mis recibos", PantallaMisRecibos),
    ("consultas", "Consultas", PantallaConsultas),
]
NOMBRE_DE_ROL = {"DIRECCION": "Dirección", "RH": "Recursos Humanos", "NOMINAS": "Nóminas",
                 "SUPERVISOR": "Supervisión", "EMPLEADO": "Empleado"}


class Aplicacion(ctk.CTk):
    def __init__(self):
        super().__init__()
        estilo.preparar_tema()
        self.title("Raya · Teocintle Panadería")
        self.geometry("1240x760")
        self.minsize(1080, 640)
        self.configure(fg_color=estilo.PAPEL)
        icono = config.RECURSOS / "raya.ico"
        if icono.exists():
            self.iconbitmap(str(icono))
        self.sesion = None
        self.mostrar_inicio_de_sesion()

    # ------------------------------------------------------------------ sesión

    def limpiar(self):
        for hijo in self.winfo_children():
            hijo.destroy()

    def mostrar_inicio_de_sesion(self):
        self.limpiar()
        panel = ctk.CTkFrame(self, fg_color=estilo.HOJA, border_color=estilo.COSTURA, border_width=1, corner_radius=8)
        panel.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(panel, text="Raya", font=estilo.letra(30, "bold"), text_color=estilo.LADRILLO).pack(padx=48, pady=(36, 0), anchor="w")
        ctk.CTkLabel(panel, text="Nómina de Teocintle Panadería", font=estilo.letra(13),
                     text_color=estilo.TINTA_SUAVE).pack(padx=48, anchor="w")

        ctk.CTkLabel(panel, text="Correo", font=estilo.letra(12, "bold"), text_color=estilo.TINTA).pack(padx=48, pady=(28, 4), anchor="w")
        self.campo_correo = ctk.CTkEntry(panel, width=320, height=36, font=estilo.letra(13),
                                         border_color=estilo.COSTURA, fg_color="#FFFFFF")
        self.campo_correo.pack(padx=48)
        ctk.CTkLabel(panel, text="Contraseña", font=estilo.letra(12, "bold"), text_color=estilo.TINTA).pack(padx=48, pady=(14, 4), anchor="w")
        self.campo_clave = ctk.CTkEntry(panel, width=320, height=36, show="•", font=estilo.letra(13),
                                        border_color=estilo.COSTURA, fg_color="#FFFFFF")
        self.campo_clave.pack(padx=48)
        self.mensaje = ctk.CTkLabel(panel, text="", font=estilo.letra(12), text_color=estilo.ROJO, wraplength=320, justify="left")
        self.mensaje.pack(padx=48, pady=(10, 0), anchor="w")
        estilo.boton_principal(panel, "Entrar", self.entrar, width=320).pack(padx=48, pady=(8, 6))
        ctk.CTkButton(panel, text="Olvidé mi contraseña", command=self.recuperar, fg_color="transparent",
                      hover_color=estilo.PAPEL, text_color=estilo.TINTA_SUAVE, font=estilo.letra(12), height=28).pack(pady=(0, 30))
        tkinter.Misc.bind(self, "<Return>", lambda _e: self.entrar())
        self.campo_correo.focus_set()

    def entrar(self):
        if self.sesion is not None:
            return
        try:
            self.sesion = seguridad.entrar(self.campo_correo.get(), self.campo_clave.get())
        except seguridad.ErrorDeAcceso as e:
            self.mensaje.configure(text=str(e))
            return
        except Exception as e:                         # la base no responde, etc.
            self.mensaje.configure(text=f"No hay conexión con la base de datos: {str(e).splitlines()[0]}")
            return
        tkinter.Misc.unbind(self, "<Return>")
        self.mostrar_marco()

    def recuperar(self):
        correo = estilo.pedir_texto("Recuperar contraseña", "Escriba su correo. Le enviaremos un código de 6 dígitos.")
        if not correo:
            return
        seguridad.pedir_codigo(correo)
        codigo = estilo.pedir_texto("Recuperar contraseña",
                                    "Si el correo existe, le llegó un código (en esta versión: carpeta salidas/buzon).\nEscriba el código:")
        if not codigo:
            return
        nueva = estilo.pedir_texto("Recuperar contraseña", "Nueva contraseña (10 o más caracteres, con letras y números):")
        if not nueva:
            return
        try:
            seguridad.cambiar_con_codigo(correo, codigo, nueva)
            estilo.avisar("Listo", "Su contraseña cambió. Ya puede entrar con ella.")
        except seguridad.ErrorDeAcceso as e:
            estilo.error(str(e))

    def salir(self):
        self.sesion = None
        self.mostrar_inicio_de_sesion()

    # ------------------------------------------------------------------ marco

    def mostrar_marco(self):
        self.limpiar()
        lateral = ctk.CTkFrame(self, fg_color=estilo.LOMO, corner_radius=0, width=230)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        ctk.CTkLabel(lateral, text="Raya", font=estilo.letra(24, "bold"), text_color="#FFFFFF").pack(padx=24, pady=(26, 0), anchor="w")
        ctk.CTkLabel(lateral, text="Teocintle Panadería", font=estilo.letra(12), text_color=estilo.LOMO_TEXTO).pack(padx=24, anchor="w")

        self.botones_menu = {}
        ctk.CTkFrame(lateral, fg_color="transparent", height=24).pack()
        for permiso, texto, clase in MENU:
            if not self.sesion.puede(permiso):
                continue
            boton = ctk.CTkButton(lateral, text=texto, anchor="w", fg_color="transparent", hover_color=estilo.LOMO_ACTIVO,
                                  text_color=estilo.LOMO_TEXTO, font=estilo.letra(14), height=38, corner_radius=6,
                                  command=lambda c=clase, t=texto: self.abrir(c, t))
            boton.pack(fill="x", padx=12, pady=1)
            self.botones_menu[texto] = boton

        pie = ctk.CTkFrame(lateral, fg_color="transparent")
        pie.pack(side="bottom", fill="x", padx=24, pady=20)
        ctk.CTkLabel(pie, text=self.sesion.nombre, font=estilo.letra(13, "bold"), text_color="#FFFFFF", wraplength=180,
                     justify="left").pack(anchor="w")
        ctk.CTkLabel(pie, text=NOMBRE_DE_ROL[self.sesion.rol], font=estilo.letra(12), text_color=estilo.LOMO_TEXTO).pack(anchor="w")
        ctk.CTkButton(pie, text="Cerrar sesión", command=self.salir, fg_color="transparent", hover_color=estilo.LOMO_ACTIVO,
                      text_color=estilo.LOMO_TEXTO, border_color="#5A4D46", border_width=1, height=30,
                      font=estilo.letra(12)).pack(anchor="w", pady=(12, 0))

        self.contenido = ctk.CTkFrame(self, fg_color=estilo.PAPEL, corner_radius=0)
        self.contenido.pack(side="left", fill="both", expand=True)
        primero = next((m for m in MENU if self.sesion.puede(m[0])), None)
        self.abrir(primero[2], primero[1])

    def abrir(self, clase, texto):
        for nombre, boton in self.botones_menu.items():
            activo = nombre == texto
            boton.configure(fg_color=estilo.LOMO_ACTIVO if activo else "transparent",
                            text_color="#FFFFFF" if activo else estilo.LOMO_TEXTO,
                            font=estilo.letra(14, "bold" if activo else "normal"))
        for hijo in self.contenido.winfo_children():
            hijo.destroy()
        pantalla = clase(self.contenido, self.sesion, self)
        pantalla.pack(fill="both", expand=True, padx=32, pady=28)

    def ir_a(self, texto):
        """Para que una pantalla mande a otra (ej. Inicio -> Incidencias)."""
        for permiso, nombre, clase in MENU:
            if nombre == texto and self.sesion.puede(permiso):
                self.abrir(clase, nombre)
