"""
Pantalla de Configuración (CU-01 y CU-17): la primera que usa el Proveedor al instalar.

Secciones en el orden en que se llenan (de lo general a lo particular):
Empresa -> Certificado (CSD) -> Áreas, Puestos y Turnos -> Usuarios.
Mientras no exista la empresa, las demás secciones avisan qué falta en vez de fallar.
"""
from tkinter import filedialog, messagebox

import customtkinter as ctk

from raya.configuracion import TIPOS_DE_JORNADA, Configuracion, Usuarios
from raya.nomina import ErrorDeNomina
from ventanas import estilo

ENTIDADES = ["AGU", "BCN", "BCS", "CAM", "CHH", "CHP", "CMX", "COA", "COL", "DUR", "GRO", "GUA", "HID", "JAL",
             "MEX", "MIC", "MOR", "NAY", "NLE", "OAX", "PUE", "QUE", "ROO", "SIN", "SLP", "SON", "TAB", "TAM",
             "TLA", "VER", "YUC", "ZAC"]                       # catálogo c_Estado del SAT
RIESGOS = ["01", "02", "03", "04", "05", "99"]                 # c_RiesgoPuesto


class PantallaConfiguracion(ctk.CTkFrame):
    def __init__(self, contenedor, sesion):
        super().__init__(contenedor, fg_color="transparent")
        self.sesion = sesion
        self.configuracion = Configuracion(sesion)
        self.usuarios = Usuarios(sesion)
        estilo.encabezado(self, "Configuración", "Empresa, certificado de sello digital, catálogos y usuarios")
        secciones = ctk.CTkTabview(self, fg_color=estilo.TARJETA, segmented_button_selected_color=estilo.AZUL,
                                   corner_radius=4)
        secciones.pack(fill="both", expand=True, padx=24, pady=(4, 14))
        self.secciones = secciones
        if sesion.puede("EMPRESA_REGISTRAR"):
            self._seccion_empresa(secciones.add("1 · Empresa"))
            self._seccion_csd(secciones.add("2 · Certificado (CSD)"))
        if sesion.puede("CATALOGOS_EDITAR") or sesion.puede("EMPRESA_REGISTRAR"):
            self._seccion_catalogos(secciones.add("3 · Áreas, puestos y turnos"))
        if sesion.puede("USUARIOS_ADMINISTRAR"):
            self._seccion_usuarios(secciones.add("4 · Usuarios"))

    # ------------------------------------------------------------------ 1 · Empresa
    def _seccion_empresa(self, marco):
        empresa = self.configuracion.empresa()
        if empresa is not None:
            texto = (f"{empresa['razon_social']}  ·  RFC {empresa['rfc']}\n"
                     f"Registro patronal {empresa['registro_patronal']}  ·  clase de riesgo {empresa['clase_riesgo']} "
                     f"(prima {empresa['prima_riesgo']} %)\n"
                     f"Domicilio fiscal: {empresa['entidad']}, C.P. {empresa['cp']}  ·  zona {empresa['zona_salarial']}"
                     f"  ·  ISN {empresa['tasa_isn']} %")
            ctk.CTkLabel(marco, text="Empresa registrada", font=(estilo.LETRA, 15, "bold"),
                         text_color=estilo.TEXTO).pack(anchor="w", padx=16, pady=(16, 4))
            ctk.CTkLabel(marco, text=texto, justify="left", text_color=estilo.TEXTO).pack(anchor="w", padx=16)
            ctk.CTkLabel(marco, text="Una instalación atiende a una sola empresa. Para corregir un dato fiscal, "
                                     "contacta a soporte de Raya.", text_color=estilo.GRIS).pack(anchor="w", padx=16,
                                                                                               pady=12)
            return
        self.campos_empresa = {}
        rejilla = ctk.CTkFrame(marco, fg_color="transparent")
        rejilla.pack(fill="x", padx=8, pady=8)
        definicion = [
            ("rfc", "RFC de la empresa (12) *", None), ("razon_social", "Razón social *", None),
            ("nombre_comercial", "Nombre comercial", None), ("registro_patronal", "Registro patronal IMSS (11) *", None),
            ("clase_riesgo", "Clase de riesgo *", ["1", "2", "3", "4", "5"]), ("prima_riesgo", "Prima de riesgo % *", None),
            ("entidad", "Estado (c_Estado) *", ENTIDADES), ("codigo_postal", "C.P. del domicilio fiscal *", None),
            ("zona_salarial", "Zona salarial *", ["GENERAL", "FRONTERA"]), ("tasa_isn", "Impuesto sobre nómina % *", None),
        ]
        for numero, (clave, etiqueta, valores) in enumerate(definicion):
            fila, columna = divmod(numero, 2)
            ctk.CTkLabel(rejilla, text=etiqueta, text_color=estilo.GRIS, font=(estilo.LETRA, 11)).grid(
                row=fila * 2, column=columna, sticky="w", padx=12, pady=(8, 0))
            if valores:
                control = ctk.CTkComboBox(rejilla, values=valores, width=260, state="readonly", corner_radius=4)
                control.set(valores[0])
            else:
                control = ctk.CTkEntry(rejilla, width=260, corner_radius=4)
            control.grid(row=fila * 2 + 1, column=columna, sticky="w", padx=12)
            self.campos_empresa[clave] = control
        self.error_empresa = ctk.CTkLabel(marco, text="", text_color=estilo.ROJO, justify="left", wraplength=700)
        self.error_empresa.pack(anchor="w", padx=20)
        estilo.boton(marco, "Registrar empresa", self.registrar_empresa, ancho=180).pack(anchor="e", padx=20, pady=10)

    def registrar_empresa(self):
        datos = {clave: control.get().strip() for clave, control in self.campos_empresa.items()}
        try:
            self.configuracion.registrar_empresa(datos)
        except ErrorDeNomina as error:
            self.error_empresa.configure(text=str(error))
            return
        messagebox.showinfo("Configuración", "Empresa registrada con las prestaciones de ley en su mínimo.\n"
                                             "Sigue con el certificado de sello digital (CSD).")
        self._recargar()

    # ------------------------------------------------------------------ 2 · CSD
    def _seccion_csd(self, marco):
        activo = self.configuracion.csd_activo()
        estado = "Sin certificado: no se podrá timbrar." if activo is None else (
            f"Certificado activo {activo[0]}, vigente del {activo[1]:%d/%m/%Y} al {activo[2]:%d/%m/%Y}.")
        ctk.CTkLabel(marco, text=estado, font=(estilo.LETRA, 13, "bold"),
                     text_color=estilo.ROJO if activo is None else estilo.VERDE).pack(anchor="w", padx=16, pady=(16, 6))
        ctk.CTkLabel(marco, text="El SAT entrega dos archivos: el certificado (.cer) y la llave privada (.key), "
                                 "protegida con una contraseña.\nLa contraseña se usa para COMPROBAR que la llave abre "
                                 "y se olvida: no se guarda. Se pedirá otra vez cada vez que se timbre.",
                     justify="left", text_color=estilo.GRIS).pack(anchor="w", padx=16)
        self.ruta_cer = ctk.CTkEntry(marco, width=520, placeholder_text="Archivo .cer")
        self.ruta_key = ctk.CTkEntry(marco, width=520, placeholder_text="Archivo .key")
        for campo, extension in ((self.ruta_cer, ".cer"), (self.ruta_key, ".key")):
            fila = ctk.CTkFrame(marco, fg_color="transparent")
            fila.pack(anchor="w", padx=16, pady=4)
            campo.pack(in_=fila, side="left")
            estilo.boton(fila, "Buscar…", lambda c=campo, e=extension: self._elegir(c, e), principal=False,
                         ancho=90).pack(side="left", padx=6)
        self.contrasena_csd = ctk.CTkEntry(marco, width=260, show="•", placeholder_text="Contraseña de la llave")
        self.contrasena_csd.pack(anchor="w", padx=16, pady=4)
        self.error_csd = ctk.CTkLabel(marco, text="", text_color=estilo.ROJO, wraplength=700, justify="left")
        self.error_csd.pack(anchor="w", padx=16)
        estilo.boton(marco, "Comprobar y guardar", self.registrar_csd, ancho=180).pack(anchor="w", padx=16, pady=8)

    def _elegir(self, campo, extension):
        ruta = filedialog.askopenfilename(filetypes=[(f"Archivo {extension}", f"*{extension}")])
        if ruta:
            campo.delete(0, "end")
            campo.insert(0, ruta)

    def registrar_csd(self):
        try:
            numero = self.configuracion.registrar_csd(self.ruta_cer.get().strip(), self.ruta_key.get().strip(),
                                                      self.contrasena_csd.get())
        except (ErrorDeNomina, FileNotFoundError, OSError) as error:
            self.error_csd.configure(text=str(error))
            return
        finally:
            self.contrasena_csd.delete(0, "end")
        messagebox.showinfo("Configuración", f"Certificado {numero} comprobado y guardado.")
        self._recargar()

    # ------------------------------------------------------------------ 3 · Catálogos
    def _seccion_catalogos(self, marco):
        if self.configuracion.empresa() is None:
            ctk.CTkLabel(marco, text="Primero registra la empresa (sección 1).", text_color=estilo.GRIS).pack(pady=30)
            return
        columnas = ctk.CTkFrame(marco, fg_color="transparent")
        columnas.pack(fill="both", expand=True)
        for indice in range(3):
            columnas.grid_columnconfigure(indice, weight=1, uniform="catalogos")
        columnas.grid_rowconfigure(0, weight=1)

        self.tabla_areas = self._lista(columnas, 0, "Áreas / centros de costo",
                                       [("clave", "Clave", 70, "w"), ("nombre", "Nombre", 180, "w")],
                                       self.nueva_area)
        self.tabla_puestos = self._lista(columnas, 1, "Puestos (tabulador)",
                                         [("nombre", "Puesto", 170, "w"), ("rango", "Salario diario", 130, "e")],
                                         self.nuevo_puesto)
        self.tabla_turnos = self._lista(columnas, 2, "Turnos",
                                        [("nombre", "Turno", 120, "w"), ("horario", "Horario", 100, "center"),
                                         ("horas", "Horas", 55, "center")], self.nuevo_turno)
        self._cargar_catalogos()

    def _lista(self, columnas, indice, titulo, definicion, al_agregar):
        caja = estilo.tarjeta(columnas)
        caja.grid(row=0, column=indice, sticky="nsew", padx=6, pady=6)
        cabeza = ctk.CTkFrame(caja, fg_color="transparent")
        cabeza.pack(fill="x", padx=8, pady=6)
        ctk.CTkLabel(cabeza, text=titulo, font=(estilo.LETRA, 13, "bold"), text_color=estilo.TEXTO).pack(side="left")
        estilo.boton(cabeza, "+ Agregar", al_agregar, ancho=90).pack(side="right")
        return estilo.tabla(caja, definicion, alto=12)

    def _cargar_catalogos(self):
        estilo.llenar(self.tabla_areas, [(a[0], a[1], a[2]) for a in self.configuracion.areas()])
        estilo.llenar(self.tabla_puestos, [(p[0], p[1], f"{p[3]:,.2f} – {p[4]:,.2f}")
                                           for p in self.configuracion.puestos()])
        estilo.llenar(self.tabla_turnos, [(t[0], t[1], f"{t[3]:%H:%M}–{t[4]:%H:%M}", t[5])
                                          for t in self.configuracion.turnos()])

    def nueva_area(self):
        Captura(self, "Nueva área", [("clave", "Clave (hasta 10)", None), ("nombre", "Nombre", None)],
                lambda d: self.configuracion.crear_area(d["clave"], d["nombre"]), self._cargar_catalogos)

    def nuevo_puesto(self):
        Captura(self, "Nuevo puesto", [("nombre", "Nombre del puesto", None),
                                       ("riesgo", "Riesgo (c_RiesgoPuesto)", RIESGOS),
                                       ("minimo", "Salario diario mínimo", None), ("maximo", "Salario diario máximo", None)],
                lambda d: self.configuracion.crear_puesto(d["nombre"], d["riesgo"], d["minimo"], d["maximo"]),
                self._cargar_catalogos)

    def nuevo_turno(self):
        jornadas = [f"{clave} {nombre}" for clave, (nombre, _) in TIPOS_DE_JORNADA.items()]
        Captura(self, "Nuevo turno", [("nombre", "Nombre", None), ("jornada", "Tipo de jornada", jornadas),
                                      ("entrada", "Entrada (HH:MM)", None), ("salida", "Salida (HH:MM)", None),
                                      ("horas", "Horas diarias", None)],
                lambda d: self.configuracion.crear_turno(d["nombre"], d["jornada"][:2], d["entrada"], d["salida"],
                                                         d["horas"]),
                self._cargar_catalogos)

    # ------------------------------------------------------------------ 4 · Usuarios
    def _seccion_usuarios(self, marco):
        ctk.CTkLabel(marco, text="Nadie ve contraseñas: el sistema genera una temporal que se entrega en persona "
                                 "y que el usuario cambia al entrar.", text_color=estilo.GRIS).pack(
            anchor="w", padx=12, pady=(8, 0))
        barra = ctk.CTkFrame(marco, fg_color="transparent")
        barra.pack(fill="x", padx=8, pady=6)
        estilo.boton(barra, "Desactivar / activar", self.cambiar_activo, peligro=True, ancho=160).pack(side="right",
                                                                                                    padx=4)
        estilo.boton(barra, "Restablecer contraseña", self.restablecer, principal=False, ancho=170).pack(side="right",
                                                                                                      padx=4)
        estilo.boton(barra, "+ Nuevo usuario", self.nuevo_usuario, ancho=150).pack(side="right", padx=4)
        caja = estilo.tarjeta(marco)
        caja.pack(fill="both", expand=True, padx=8, pady=6)
        self.tabla_usuarios = estilo.tabla(caja, [
            ("correo", "Correo", 260, "w"), ("nombre", "Nombre", 220, "w"), ("rol", "Rol", 110, "center"),
            ("estado", "Estado", 90, "center"), ("ultimo", "Último acceso", 130, "center")], alto=14)
        self._cargar_usuarios()

    def _cargar_usuarios(self):
        filas = []
        for id_usuario, correo, nombre, rol, activo, ultimo, bloqueado in self.usuarios.listar():
            estado = "BLOQUEADO" if bloqueado else ("ACTIVO" if activo else "BAJA")
            filas.append((id_usuario, correo, nombre, rol, estado,
                          ultimo.strftime("%d/%m/%Y %H:%M") if ultimo else "nunca"))
        estilo.llenar(self.tabla_usuarios, filas, columna_estado=4)

    def nuevo_usuario(self):
        roles = self.usuarios.roles()
        empresa = self.configuracion.empresa()
        if empresa is None:
            messagebox.showinfo("Usuarios", "Primero registra la empresa: cada usuario pertenece a ella.")
            return

        def crear(datos):
            id_rol = next(r[0] for r in roles if r[1] == datos["rol"])
            _, temporal = self.usuarios.crear(datos["correo"], datos["nombre"], id_rol, empresa["id"])
            messagebox.showinfo("Usuario creado",
                                f"Contraseña temporal de {datos['correo']}:\n\n{temporal}\n\n"
                                "Entrégala en persona. No se volverá a mostrar y se pedirá cambiarla al entrar.")
        Captura(self, "Nuevo usuario", [("correo", "Correo", None), ("nombre", "Nombre", None),
                                        ("rol", "Rol", [r[1] for r in roles])], crear, self._cargar_usuarios)

    def restablecer(self):
        id_usuario = estilo.seleccionado(self.tabla_usuarios)
        if id_usuario is None:
            return
        if not messagebox.askyesno("Usuarios", "¿Generar una contraseña temporal nueva para este usuario?"):
            return
        temporal = self.usuarios.restablecer(id_usuario)
        messagebox.showinfo("Usuarios", f"Contraseña temporal:\n\n{temporal}\n\nNo se volverá a mostrar.")
        self._cargar_usuarios()

    def cambiar_activo(self):
        id_usuario = estilo.seleccionado(self.tabla_usuarios)
        if id_usuario is None:
            return
        estado = self.tabla_usuarios.item(str(id_usuario), "values")[3]
        try:
            self.usuarios.activar(id_usuario, estado != "ACTIVO")
        except ErrorDeNomina as error:
            messagebox.showwarning("Usuarios", str(error))
        self._cargar_usuarios()

    def _recargar(self):
        padre = self.master
        self.destroy()
        PantallaConfiguracion(padre, self.sesion).pack(fill="both", expand=True)


class Captura(ctk.CTkToplevel):
    """Cuadro chico y genérico de captura: etiquetas, campos y una función que guarda."""

    def __init__(self, padre, titulo, campos, guardar, al_terminar):
        super().__init__(padre)
        estilo.poner_icono(self)
        self.title(titulo)
        self.geometry(f"380x{150 + 62 * len(campos)}")
        self.configure(fg_color=estilo.FONDO)
        self.transient(padre.winfo_toplevel())
        self.grab_set()
        self.guardar_con, self.al_terminar = guardar, al_terminar
        self.controles = {}
        for clave, etiqueta, valores in campos:
            ctk.CTkLabel(self, text=etiqueta, text_color=estilo.GRIS).pack(anchor="w", padx=24, pady=(8, 0))
            if valores:
                control = ctk.CTkComboBox(self, values=valores, width=320, state="readonly")
                control.set(valores[0])
            else:
                control = ctk.CTkEntry(self, width=320)
            control.pack(padx=24)
            self.controles[clave] = control
        self.error = ctk.CTkLabel(self, text="", text_color=estilo.ROJO, wraplength=330, justify="left")
        self.error.pack(pady=4)
        estilo.boton(self, "Guardar", self.guardar).pack(pady=6)

    def guardar(self):
        datos = {clave: control.get().strip() for clave, control in self.controles.items()}
        try:
            self.guardar_con(datos)
        except ErrorDeNomina as error:
            self.error.configure(text=str(error))
            return
        self.al_terminar()
        self.destroy()
