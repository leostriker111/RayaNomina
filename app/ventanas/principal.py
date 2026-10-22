"""
La ventana de Raya: inicio de sesión, menú lateral y pantalla de inicio.

    python app/raya_app.py          (o doble clic en correr.bat)

El menú se arma con los PERMISOS de la sesión: si el rol no tiene permiso para
una pantalla, la opción ni siquiera aparece (y aunque apareciera, los módulos de
raya/ vuelven a revisar el permiso antes de tocar la base).
"""
from tkinter import messagebox

import customtkinter as ctk
import psycopg

from raya.acceso import Acceso, ErrorDeAcceso
from raya.configuracion import Configuracion
from raya.nomina import ErrorDeNomina, Nomina
from raya.reportes import Reportes
from ventanas import estilo
from ventanas.pantalla_configuracion import PantallaConfiguracion
from ventanas.pantalla_empleados import PantallaEmpleados
from ventanas.pantalla_mis_recibos import PantallaMisRecibos
from ventanas.pantalla_incidencias import PantallaIncidencias
from ventanas.pantalla_nomina import PantallaNomina
from ventanas.pantalla_reportes import PantallaReportes

# (texto del menú, clase de la pantalla, permisos que la abren)
MENU = [
    ("Inicio", None, None),
    ("Empleados", PantallaEmpleados, ("EMPLEADOS_VER",)),
    ("Incidencias", PantallaIncidencias, ("INCIDENCIAS_CAPTURAR", "INCIDENCIAS_APROBAR")),
    ("Nómina", PantallaNomina, ("NOMINA_CALCULAR", "NOMINA_AUTORIZAR", "NOMINA_TIMBRAR")),
    ("Reportes", PantallaReportes, ("REPORTES_VER", "NOMINA_AUTORIZAR")),
    ("Mis recibos", PantallaMisRecibos, ("RECIBOS_PROPIOS",)),
    ("Configuración", PantallaConfiguracion, ("EMPRESA_REGISTRAR", "CATALOGOS_EDITAR", "USUARIOS_ADMINISTRAR")),
]


class Aplicacion(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        self.title("Raya · Nómina")
        estilo.poner_icono(self)
        self.geometry("1280x720")          # cabe en una laptop de 1366 x 768
        self.minsize(1100, 640)
        self.configure(fg_color=estilo.FONDO)
        estilo.preparar_tablas()
        self.sesion = None
        self.raiz = None
        self.mostrar_inicio_de_sesion()

    def limpiar(self):
        if self.raiz is not None:
            self.raiz.destroy()

    # ------------------------------------------------------------------ inicio de sesión
    def mostrar_inicio_de_sesion(self):
        self.limpiar()
        self.sesion = None
        self.raiz = ctk.CTkFrame(self, fg_color=estilo.AZUL, corner_radius=0)
        self.raiz.pack(fill="both", expand=True)
        tarjeta = estilo.tarjeta(self.raiz)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(tarjeta, text="raya", font=(estilo.LETRA, 40, "bold"), text_color=estilo.AZUL).pack(padx=60, pady=(34, 0))
        ctk.CTkLabel(tarjeta, text="lo justo, a tiempo", font=(estilo.LETRA, 13), text_color=estilo.GRIS).pack(pady=(0, 22))
        self.campo_correo = ctk.CTkEntry(tarjeta, width=320, height=36, placeholder_text="correo", corner_radius=4)
        self.campo_correo.pack(padx=40, pady=6)
        self.campo_contrasena = ctk.CTkEntry(tarjeta, width=320, height=36, placeholder_text="contraseña", show="•",
                                             corner_radius=4)
        self.campo_contrasena.pack(padx=40, pady=6)
        self.campo_contrasena.bind("<Return>", lambda evento: self.entrar())
        estilo.boton(tarjeta, "Entrar", self.entrar, ancho=320).pack(padx=40, pady=(14, 6))
        self.mensaje = ctk.CTkLabel(tarjeta, text="", text_color=estilo.ROJO, wraplength=320)
        self.mensaje.pack(padx=40, pady=(2, 0))
        ctk.CTkButton(tarjeta, text="¿Olvidaste tu contraseña?", fg_color="transparent", hover_color="#EEF1F4",
                      text_color=estilo.AZUL_CLARO, font=(estilo.LETRA, 12, "underline"), height=24,
                      command=lambda: RecuperarContrasena(self, self.campo_correo.get())).pack(pady=(0, 22))
        self.campo_correo.focus()

    def entrar(self):
        try:
            self.sesion = Acceso().entrar(self.campo_correo.get(), self.campo_contrasena.get())
        except ErrorDeAcceso as error:
            self.mensaje.configure(text=str(error))
            self.campo_contrasena.delete(0, "end")
            return
        except psycopg.OperationalError:
            self.mensaje.configure(text="No hay conexión con PostgreSQL. ¿Está prendido? (pg_ctl start)")
            return
        self.mostrar_shell()
        if self.sesion.debe_cambiar_contrasena:      # RF-USR-04: primer acceso
            CambiarContrasena(self, self.sesion)

    # ------------------------------------------------------------------ shell (menú + contenido)
    def mostrar_shell(self):
        self.limpiar()
        self.raiz = ctk.CTkFrame(self, fg_color=estilo.FONDO, corner_radius=0)
        self.raiz.pack(fill="both", expand=True)

        lateral = ctk.CTkFrame(self.raiz, fg_color=estilo.AZUL, corner_radius=0, width=220)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        ctk.CTkLabel(lateral, text="raya", font=(estilo.LETRA, 30, "bold"), text_color="white").pack(anchor="w", padx=22, pady=(22, 0))
        empresa = Configuracion(self.sesion).empresa()
        self.nombre_empresa = "Empresa sin registrar"
        if empresa is not None:
            self.nombre_empresa = empresa["nombre_comercial"] or empresa["razon_social"]
        ctk.CTkLabel(lateral, text=self.nombre_empresa, font=(estilo.LETRA, 12), text_color="#C7D2E0",
                     wraplength=180, justify="left").pack(anchor="w", padx=22, pady=(0, 24))
        self.botones_menu = {}
        for texto, pantalla, permisos in MENU:
            if permisos and not any(self.sesion.puede(p) for p in permisos):
                continue
            boton = ctk.CTkButton(lateral, text=texto, anchor="w", height=40, corner_radius=0, fg_color="transparent",
                                  border_spacing=20,
                                  hover_color=estilo.AZUL_CLARO, text_color="white", font=(estilo.LETRA, 14),
                                  command=lambda t=texto, p=pantalla: self.abrir(t, p))
            boton.pack(fill="x", padx=0)
            self.botones_menu[texto] = boton
        ctk.CTkLabel(lateral, text=f"{self.sesion.nombre}\n{self.sesion.rol}", font=(estilo.LETRA, 12),
                     text_color="#C7D2E0", justify="left").pack(side="bottom", anchor="w", padx=22, pady=(4, 18))
        ctk.CTkButton(lateral, text="Cambiar contraseña", height=32, corner_radius=4, fg_color="transparent",
                      text_color="#C7D2E0", hover_color=estilo.AZUL_CLARO,
                      command=lambda: CambiarContrasena(self, self.sesion)).pack(side="bottom", fill="x", padx=22)
        ctk.CTkButton(lateral, text="Cerrar sesión", height=32, corner_radius=4, fg_color="transparent",
                      border_width=1, border_color="#C7D2E0", text_color="white", hover_color=estilo.AZUL_CLARO,
                      command=self.mostrar_inicio_de_sesion).pack(side="bottom", fill="x", padx=22, pady=4)

        self.contenido = ctk.CTkFrame(self.raiz, fg_color=estilo.FONDO, corner_radius=0)
        self.contenido.pack(side="left", fill="both", expand=True)
        if empresa is None and self.sesion.puede("EMPRESA_REGISTRAR"):
            # Instalación nueva: lo único que se puede hacer es registrar la empresa
            self.abrir("Configuración", PantallaConfiguracion)
        else:
            self.abrir("Inicio", None)

    def abrir(self, texto, pantalla):
        for nombre, boton in self.botones_menu.items():
            boton.configure(fg_color=estilo.AZUL_CLARO if nombre == texto else "transparent")
        for hijo in self.contenido.winfo_children():
            hijo.destroy()
        if pantalla is None:
            self.pantalla_inicio()
        else:
            pantalla(self.contenido, self.sesion).pack(fill="both", expand=True)

    def pantalla_inicio(self):
        """Tarjetas de indicadores (las "tiles" de Fiori): lo primero que hay que atender."""
        subtitulo = f"Resumen de la nómina de {self.nombre_empresa}"
        if self.sesion.puede("RECIBOS_PROPIOS"):
            subtitulo = f"Tu nómina en {self.nombre_empresa}"
        estilo.encabezado(self.contenido, f"Hola, {self.sesion.nombre}", subtitulo)
        fila = ctk.CTkFrame(self.contenido, fg_color="transparent")
        fila.pack(fill="x", padx=18, pady=10)
        if self.sesion.puede("RECIBOS_PROPIOS"):
            # El empleado solo ve lo suyo: nunca indicadores de la empresa (costos, plantilla)
            tarjetas = self._tarjetas_del_empleado()
        else:
            try:
                datos = Reportes(self.sesion).indicadores()
            except psycopg.Error:
                return
            ultimo = datos["ultimo"]
            tarjetas = [
                ("Empleados activos", str(datos["activos"]), estilo.AZUL),
                ("Periodos sin cerrar", str(datos["abiertos"]), estilo.AMBAR if datos["abiertos"] else estilo.VERDE),
                ("Incidencias por aprobar", str(datos["pendientes"]),
                 estilo.AMBAR if datos["pendientes"] else estilo.VERDE),
                ("Contratos por vencer (15 días)", str(datos["por_vencer"]),
                 estilo.ROJO if datos["por_vencer"] else estilo.VERDE),
            ]
            if self.sesion.puede("REPORTES_VER") or self.sesion.puede("NOMINA_AUTORIZAR"):
                tarjetas.append(("Costo del último periodo", f"$ {ultimo[3]:,.0f}" if ultimo else "—", estilo.AZUL))
        for titulo, valor, color in tarjetas:
            tarjeta = estilo.tarjeta(fila, width=200, height=120)
            tarjeta.pack(side="left", padx=6)
            tarjeta.pack_propagate(False)
            ctk.CTkLabel(tarjeta, text=titulo, font=(estilo.LETRA, 12), text_color=estilo.GRIS,
                         wraplength=170, justify="left").pack(anchor="w", padx=14, pady=(14, 0))
            ctk.CTkLabel(tarjeta, text=valor, font=(estilo.LETRA, 30, "bold"), text_color=color).pack(anchor="w", padx=14)

    def _tarjetas_del_empleado(self):
        """Lo único que ve el trabajador en su inicio: su último recibo."""
        try:
            recibos = Nomina(self.sesion).mis_recibos()
        except (ErrorDeNomina, psycopg.Error):
            recibos = []
        if not recibos:
            return [("Tu último recibo", "—", estilo.GRIS)]
        ultimo = recibos[0]
        return [("Tu último pago neto", f"$ {ultimo[6]:,.2f}", estilo.VERDE),
                ("Fecha de pago", f"{ultimo[3]:%d/%m/%Y}", estilo.AZUL),
                ("Recibos disponibles", str(len(recibos)), estilo.AZUL)]


class RecuperarContrasena(ctk.CTkToplevel):
    """
    Dos pasos: 1) pedir el código al correo; 2) escribir el código y la contraseña nueva.
    El mensaje del paso 1 es el mismo exista o no el correo (no revela quién está registrado).
    """

    def __init__(self, padre, correo):
        super().__init__(padre)
        estilo.poner_icono(self)
        self.title("Restablecer contraseña")
        self.geometry("400x470")
        self.transient(padre)
        self.grab_set()
        ctk.CTkLabel(self, text="1. Tu correo", text_color=estilo.GRIS).pack(anchor="w", padx=24, pady=(16, 0))
        self.correo = ctk.CTkEntry(self, width=340)
        self.correo.insert(0, correo)
        self.correo.pack(padx=24)
        estilo.boton(self, "Enviarme un código", self.pedir, principal=False, ancho=340).pack(padx=24, pady=8)
        self.aviso = ctk.CTkLabel(self, text="", text_color=estilo.GRIS, wraplength=340, justify="left")
        self.aviso.pack(padx=24)
        self.campos = []
        for texto in ("2. Código de 6 dígitos", "Contraseña nueva (10+ caracteres, letras y números)",
                      "Repite la contraseña nueva"):
            ctk.CTkLabel(self, text=texto, text_color=estilo.GRIS).pack(anchor="w", padx=24, pady=(8, 0))
            campo = ctk.CTkEntry(self, width=340, show="" if texto.startswith("2.") else "•")
            campo.pack(padx=24)
            self.campos.append(campo)
        self.error = ctk.CTkLabel(self, text="", text_color=estilo.ROJO, wraplength=340)
        self.error.pack(pady=4)
        estilo.boton(self, "Cambiar contraseña", self.cambiar, ancho=340).pack(padx=24, pady=4)

    def pedir(self):
        try:
            modo = Acceso().solicitar_codigo(self.correo.get())
        except (psycopg.Error, OSError):
            self.error.configure(text="No se pudo enviar el código. Revisa la conexión e inténtalo de nuevo.")
            return
        texto = "Si el correo está registrado, te llegará un código que vence en 15 minutos."
        if modo == "PRUEBA":
            texto += "\n(Modo de pruebas: el correo está en la carpeta buzon_pruebas.)"
        self.aviso.configure(text=texto)

    def cambiar(self):
        codigo, nueva, otra = (campo.get() for campo in self.campos)
        if nueva != otra:
            self.error.configure(text="Las contraseñas nuevas no coinciden.")
            return
        try:
            Acceso().restablecer_con_codigo(self.correo.get(), codigo, nueva)
        except ErrorDeAcceso as error:
            self.error.configure(text=str(error))
            return
        messagebox.showinfo("Raya", "Listo: ya puedes entrar con tu contraseña nueva.", parent=self)
        self.destroy()


class CambiarContrasena(ctk.CTkToplevel):
    """RF-USR-04. Pide la actual (para que nadie la cambie si dejaron la sesión abierta) y la nueva dos veces."""

    def __init__(self, padre, sesion):
        super().__init__(padre)
        estilo.poner_icono(self)
        self.sesion = sesion
        self.title("Cambiar contraseña")
        self.geometry("380x330")
        self.transient(padre)
        self.grab_set()
        self.campos = []
        for texto in ("Contraseña actual", "Nueva (10+ caracteres, letras y números)", "Repite la nueva"):
            ctk.CTkLabel(self, text=texto, text_color=estilo.GRIS).pack(anchor="w", padx=24, pady=(10, 0))
            campo = ctk.CTkEntry(self, width=320, show="•")
            campo.pack(padx=24)
            self.campos.append(campo)
        self.error = ctk.CTkLabel(self, text="", text_color=estilo.ROJO, wraplength=320)
        self.error.pack(pady=6)
        estilo.boton(self, "Guardar", self.guardar).pack(pady=6)

    def guardar(self):
        actual, nueva, otra = (campo.get() for campo in self.campos)
        if nueva != otra:
            self.error.configure(text="Las contraseñas nuevas no coinciden.")
            return
        try:
            Acceso().cambiar_contrasena(self.sesion.id_usuario, actual, nueva)
        except ErrorDeAcceso as error:
            self.error.configure(text=str(error))
            return
        messagebox.showinfo("Raya", "Contraseña cambiada.", parent=self)
        self.destroy()
