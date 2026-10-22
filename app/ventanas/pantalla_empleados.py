"""
Pantalla de Empleados: el CRUD obligatorio (Alta, Consulta, Cambio y Baja).

Lista con búsqueda (Consulta) y un formulario por secciones que sirve para Alta
y para Cambio, igual que la "página de objeto" de SAP Fiori: Datos personales /
Puesto y contrato. La forma de pago y la baja tienen su propio cuadro porque
tienen reglas propias (consentimiento del trabajador; baja lógica).
"""
import tkinter
from datetime import date
from tkinter import messagebox

import customtkinter as ctk

from raya.empleados import Empleados
from raya.nomina import ErrorDeNomina
from ventanas import estilo

TIPOS_CONTRATO = {"01": "Tiempo indeterminado", "02": "Obra determinada", "03": "Tiempo determinado",
                  "04": "Temporada", "05": "Sujeto a prueba", "06": "Capacitación inicial"}
MODALIDADES = ["NINGUNA", "PRUEBA", "CAPACITACION_INICIAL"]
PERIODICIDADES = {"02": "Semanal", "04": "Quincenal"}
MOTIVOS_BAJA = ["RENUNCIA", "TERMINO_CONTRATO", "DESPIDO_JUSTIFICADO", "DESPIDO_INJUSTIFICADO", "DEFUNCION",
                "JUBILACION", "NO_ACREDITO_PRUEBA"]


class PantallaEmpleados(ctk.CTkFrame):
    def __init__(self, contenedor, sesion):
        super().__init__(contenedor, fg_color="transparent")
        self.sesion = sesion
        self.empleados = Empleados(sesion)
        self.catalogos = self.empleados.catalogos()
        estilo.encabezado(self, "Empleados", "Alta, consulta, cambio y baja del personal de la empresa")

        barra = estilo.barra(self)
        self.busqueda = ctk.CTkEntry(barra, width=280, placeholder_text="Buscar por nombre, número, RFC o área",
                                     corner_radius=4)
        self.busqueda.pack(side="left")
        self.busqueda.bind("<KeyRelease>", lambda evento: self.cargar())
        self.ver_bajas = ctk.CTkCheckBox(barra, text="Incluir bajas", command=self.cargar)
        self.ver_bajas.pack(side="left", padx=14)
        if sesion.puede("EMPLEADOS_EDITAR"):
            estilo.boton(barra, "Dar de baja", self.baja, peligro=True).pack(side="right", padx=4)
            estilo.boton(barra, "Forma de pago", self.forma_de_pago, principal=False).pack(side="right", padx=4)
            estilo.boton(barra, "Editar", self.editar, principal=False).pack(side="right", padx=4)
            estilo.boton(barra, "+ Nuevo empleado", self.nuevo, ancho=160).pack(side="right", padx=4)

        marco = estilo.tarjeta(self)
        marco.pack(fill="both", expand=True, padx=24, pady=(4, 8))
        self.tabla = estilo.tabla(marco, [
            ("numero", "No.", 70, "w"), ("nombre", "Nombre", 260, "w"), ("rfc", "RFC", 130, "w"),
            ("area", "Área", 170, "w"), ("puesto", "Puesto", 190, "w"), ("salario", "Salario diario", 110, "e"),
            ("contrato", "Contrato", 70, "center"), ("modalidad", "Modalidad", 150, "w"),
            ("estatus", "Estatus", 80, "center")], alto=18)
        self.tabla.bind("<Double-1>", lambda evento: self.editar())
        self.contador = ctk.CTkLabel(self, text="", text_color=estilo.GRIS)
        self.contador.pack(anchor="w", padx=26, pady=(0, 10))
        self.cargar()

    def cargar(self):
        filas = self.empleados.listar(self.busqueda.get(), solo_activos=not self.ver_bajas.get())
        estilo.llenar(self.tabla, filas, columna_estado=9)
        self.contador.configure(text=f"{len(filas)} empleados")

    def _elegido(self):
        id_empleado = estilo.seleccionado(self.tabla)
        if id_empleado is None:
            messagebox.showinfo("Empleados", "Primero selecciona un empleado de la lista.")
        return id_empleado

    def nuevo(self):
        Formulario(self, self.empleados, self.catalogos, None, al_guardar=self.cargar)

    def editar(self):
        id_empleado = self._elegido()
        if id_empleado:
            Formulario(self, self.empleados, self.catalogos, id_empleado, al_guardar=self.cargar)

    def forma_de_pago(self):
        id_empleado = self._elegido()
        if id_empleado:
            FormaDePago(self, self.empleados, self.catalogos, id_empleado, al_guardar=self.cargar)

    def baja(self):
        id_empleado = self._elegido()
        if not id_empleado:
            return
        datos = self.empleados.obtener(id_empleado)
        dialogo = ctk.CTkInputDialog(title="Dar de baja",
                                     text=f"Motivo de baja de {datos['nombre']} {datos['primer_apellido']}:\n"
                                          + ", ".join(MOTIVOS_BAJA))
        motivo = (dialogo.get_input() or "").strip().upper()
        if not motivo:
            return
        if motivo not in MOTIVOS_BAJA:
            messagebox.showwarning("Dar de baja", "Escribe uno de los motivos de la lista.")
            return
        if not messagebox.askyesno("Dar de baja", "La baja es lógica: el expediente y los recibos se conservan. ¿Continuar?"):
            return
        try:
            self.empleados.dar_de_baja(id_empleado, date.today(), motivo)
        except ErrorDeNomina as error:
            messagebox.showwarning("Dar de baja", str(error))
        self.cargar()


class Formulario(ctk.CTkToplevel):
    """Alta (id_empleado None) o Cambio. Dos secciones, como una página de objeto."""

    def __init__(self, padre, empleados, catalogos, id_empleado, al_guardar):
        super().__init__(padre)
        estilo.poner_icono(self)
        self.empleados, self.catalogos, self.id_empleado, self.al_guardar = empleados, catalogos, id_empleado, al_guardar
        self.title("Nuevo empleado" if id_empleado is None else "Editar empleado")
        self.geometry("760x640")
        self.configure(fg_color=estilo.FONDO)
        self.transient(padre.winfo_toplevel())
        self.grab_set()          # modal: no se puede tocar la ventana de atrás hasta cerrar esta
        self.campos = {}

        secciones = ctk.CTkTabview(self, fg_color=estilo.TARJETA, segmented_button_selected_color=estilo.AZUL,
                                   corner_radius=4)
        secciones.pack(fill="both", expand=True, padx=16, pady=(12, 6))
        personales = secciones.add("Datos personales")
        laborales = secciones.add("Puesto y contrato")
        self._campos_personales(personales)
        self._campos_laborales(laborales)
        if id_empleado is None:
            # En el alta la forma de pago se captura del formato que el trabajador firma al contratarse
            self._campos_de_pago(secciones.add("Forma de pago"))

        pie = ctk.CTkFrame(self, fg_color="transparent")
        pie.pack(fill="x", padx=16, pady=(4, 14))
        self.errores = ctk.CTkLabel(pie, text="", text_color=estilo.ROJO, justify="left", wraplength=470)
        self.errores.pack(side="left")
        estilo.boton(pie, "Guardar", self.guardar).pack(side="right", padx=4)
        estilo.boton(pie, "Cancelar", self.destroy, principal=False).pack(side="right", padx=4)
        if id_empleado is not None:
            self._cargar(empleados.obtener(id_empleado))

    def _campo(self, contenedor, fila, columna, etiqueta, clave, valores=None, ancho=230, columnas=1):
        ctk.CTkLabel(contenedor, text=etiqueta, text_color=estilo.GRIS, font=(estilo.LETRA, 11)).grid(
            row=fila * 2, column=columna, columnspan=columnas, sticky="w", padx=12, pady=(8, 0))
        if valores is None:
            control = ctk.CTkEntry(contenedor, width=ancho, corner_radius=4)
        else:
            control = ctk.CTkComboBox(contenedor, width=ancho, values=valores, state="readonly", corner_radius=4)
        control.grid(row=fila * 2 + 1, column=columna, columnspan=columnas, sticky="w", padx=12)
        self.campos[clave] = control

    def _campos_personales(self, marco):
        self._campo(marco, 0, 0, "Número de empleado *", "numero_empleado")
        self._campo(marco, 0, 1, "Correo *", "correo")
        self._campo(marco, 1, 0, "Nombre(s) *", "nombre")
        self._campo(marco, 1, 1, "Primer apellido *", "primer_apellido")
        self._campo(marco, 2, 0, "Segundo apellido", "segundo_apellido")
        self._campo(marco, 2, 1, "Sexo *", "sexo", ["H", "M", "X"])
        self._campo(marco, 3, 0, "RFC (13) *", "rfc")
        self._campo(marco, 3, 1, "CURP (18) *", "curp")
        self._campo(marco, 4, 0, "NSS (11) *", "nss")
        self._campo(marco, 4, 1, "Fecha de nacimiento * (AAAA-MM-DD)", "fecha_nacimiento")
        self._campo(marco, 5, 0, "Código postal *", "codigo_postal")
        self._campo(marco, 5, 1, "Teléfono", "telefono")
        self._campo(marco, 6, 0, "Estado civil", "estado_civil",
                    ["", "SOLTERO", "CASADO", "UNION_LIBRE", "DIVORCIADO", "VIUDO"])
        self._campo(marco, 6, 1, "Domicilio", "domicilio")

    def _campos_laborales(self, marco):
        self._campo(marco, 0, 0, "Área *", "area", [n for _, n in self.catalogos["areas"]])
        self._campo(marco, 0, 1, "Puesto *", "puesto", [p[1] for p in self.catalogos["puestos"]])
        self._campo(marco, 1, 0, "Turno *", "turno", [n for _, n in self.catalogos["turnos"]])
        self._campo(marco, 1, 1, "Fecha de ingreso * (AAAA-MM-DD)", "fecha_ingreso")
        self._campo(marco, 2, 0, "Tipo de contrato * (art. 35 LFT)", "tipo_contrato",
                    [f"{k} {v}" for k, v in TIPOS_CONTRATO.items()])
        self._campo(marco, 2, 1, "Modalidad", "modalidad", MODALIDADES)
        self._campo(marco, 3, 0, "Fin del contrato (si es determinado)", "fecha_fin")
        self._campo(marco, 3, 1, "Fin de prueba / capacitación", "fin_modalidad")
        self._campo(marco, 4, 0, "Salario diario *", "salario_diario")
        self._campo(marco, 4, 1, "Periodicidad de pago *", "periodicidad", list(PERIODICIDADES.values()))
        ctk.CTkLabel(marco, text="El salario no puede ser menor al mínimo vigente; cambiarlo deja historial "
                                 "y requiere permiso de salarios.", text_color=estilo.GRIS, wraplength=460, justify="left",
                     font=(estilo.LETRA, 11)).grid(row=10, column=0, columnspan=2, sticky="w", padx=12, pady=12)

    def _campos_de_pago(self, marco):
        self._campo(marco, 0, 0, "Forma de pago * (la elige el trabajador)", "metodo",
                    ["TRANSFERENCIA", "EFECTIVO", "CHEQUE"])
        self._campo(marco, 0, 1, "Banco", "banco", [""] + [f"{c} {n}" for c, n in self.catalogos["bancos"]])
        self._campo(marco, 1, 0, "CLABE (18 dígitos)", "clabe")
        self._campo(marco, 1, 1, "Titular (si se deja vacío: el trabajador)", "titular")
        self._campo(marco, 2, 0, "Evidencia del consentimiento *", "evidencia_pago", ancho=484, columnas=2)
        self._poner("metodo", "TRANSFERENCIA")
        self._poner("evidencia_pago", f"Formato FP-01 firmado en la contratación el {date.today():%d/%m/%Y}")
        ctk.CTkLabel(marco, text="Art. 101 LFT: el patrón no puede imponer el banco. Si después el trabajador quiere "
                                 "cambiarlo, firma un formato nuevo y RH usa «Forma de pago» en la lista.",
                     text_color=estilo.GRIS, wraplength=460, justify="left", font=(estilo.LETRA, 11)).grid(
            row=10, column=0, columnspan=2, sticky="w", padx=12, pady=12)

    def _poner(self, clave, valor):
        control = self.campos[clave]
        if isinstance(control, ctk.CTkComboBox):
            control.set(valor or "")
        else:
            control.delete(0, "end")
            control.insert(0, "" if valor is None else str(valor))

    def _cargar(self, d):
        for clave in ["numero_empleado", "correo", "nombre", "primer_apellido", "segundo_apellido", "sexo", "rfc",
                      "curp", "nss", "fecha_nacimiento", "codigo_postal", "telefono", "estado_civil", "domicilio",
                      "fecha_ingreso", "modalidad", "fecha_fin", "fin_modalidad", "salario_diario"]:
            self._poner(clave, d[clave])
        self._poner("area", dict(self.catalogos["areas"])[d["id_area"]])
        self._poner("puesto", {p[0]: p[1] for p in self.catalogos["puestos"]}[d["id_puesto"]])
        self._poner("turno", dict(self.catalogos["turnos"])[d["id_turno"]])
        self._poner("tipo_contrato", f"{d['tipo_contrato']} {TIPOS_CONTRATO.get(d['tipo_contrato'], '')}")
        self._poner("periodicidad", PERIODICIDADES.get(d["periodicidad_pago"], ""))
        for clave in ("numero_empleado", "rfc", "curp", "nss", "fecha_nacimiento", "fecha_ingreso", "tipo_contrato"):
            self.campos[clave].configure(state="disabled")   # identidad y contrato no se editan aquí

    def _leer(self):
        datos = {clave: control.get().strip() for clave, control in self.campos.items()}
        datos["id_area"] = next((i for i, n in self.catalogos["areas"] if n == datos["area"]), None)
        datos["id_puesto"] = next((p[0] for p in self.catalogos["puestos"] if p[1] == datos["puesto"]), None)
        datos["id_turno"] = next((i for i, n in self.catalogos["turnos"] if n == datos["turno"]), None)
        datos["tipo_contrato"] = datos["tipo_contrato"][:2]
        datos["periodicidad_pago"] = next((k for k, v in PERIODICIDADES.items() if v == datos["periodicidad"]), "")
        if "banco" in datos:
            datos["clave_banco"] = datos["banco"][:3] or None
        return datos

    def guardar(self):
        datos = self._leer()
        try:
            if self.id_empleado is None:
                self.empleados.alta(datos)
                messagebox.showinfo("Empleados", "Empleado dado de alta con su contrato, salario y forma de pago.",
                                    parent=self)
            else:
                self.empleados.cambiar(self.id_empleado, datos)
        except ErrorDeNomina as error:
            self.errores.configure(text=str(error))
            return
        self.al_guardar()
        self.destroy()


class FormaDePago(ctk.CTkToplevel):
    """RF-PAG-02/03: RH captura lo que el trabajador ELIGIÓ, con la evidencia de su respuesta."""

    def __init__(self, padre, empleados, catalogos, id_empleado, al_guardar):
        super().__init__(padre)
        estilo.poner_icono(self)
        self.empleados, self.id_empleado, self.al_guardar = empleados, id_empleado, al_guardar
        self.bancos = catalogos["bancos"]
        datos = empleados.obtener(id_empleado)
        self.title("Forma de pago")
        self.geometry("520x470")
        self.configure(fg_color=estilo.FONDO)
        self.transient(padre.winfo_toplevel())
        self.grab_set()
        marco = estilo.tarjeta(self)
        marco.pack(fill="both", expand=True, padx=16, pady=16)
        ctk.CTkLabel(marco, text=f"{datos['nombre']} {datos['primer_apellido']}", font=(estilo.LETRA, 16, "bold"),
                     text_color=estilo.TEXTO).pack(anchor="w", padx=16, pady=(14, 0))
        ctk.CTkLabel(marco, text="Art. 101 LFT: el trabajador elige; la empresa no puede imponer el banco.",
                     text_color=estilo.GRIS).pack(anchor="w", padx=16)
        self.metodo = ctk.CTkSegmentedButton(marco, values=["TRANSFERENCIA", "EFECTIVO", "CHEQUE"],
                                             selected_color=estilo.AZUL)
        self.metodo.set(datos["metodo"] or "TRANSFERENCIA")
        self.metodo.pack(anchor="w", padx=16, pady=12)
        self.banco = ctk.CTkComboBox(marco, width=300, values=[f"{c} {n}" for c, n in self.bancos], state="readonly")
        self.banco.set(next((f"{c} {n}" for c, n in self.bancos if c == datos["clave_banco"]), ""))
        self.banco.pack(anchor="w", padx=16, pady=4)
        self.clabe = ctk.CTkEntry(marco, width=300, placeholder_text="CLABE (18 dígitos)")
        self.clabe.insert(0, datos["clabe"] or "")
        self.clabe.pack(anchor="w", padx=16, pady=4)
        self.titular = ctk.CTkEntry(marco, width=300, placeholder_text="Titular de la cuenta")
        self.titular.insert(0, f"{datos['nombre']} {datos['primer_apellido']} {datos['segundo_apellido'] or ''}".strip())
        self.titular.pack(anchor="w", padx=16, pady=4)
        self.evidencia = ctk.CTkTextbox(marco, width=460, height=80)
        self.evidencia.insert("1.0", "Formato FP-01 de cambio de forma de pago firmado el "
                              + date.today().strftime("%d/%m/%Y") + ": ")
        self.evidencia.pack(anchor="w", padx=16, pady=6)
        self.error = ctk.CTkLabel(marco, text="", text_color=estilo.ROJO, wraplength=460)
        self.error.pack(anchor="w", padx=16)
        estilo.boton(marco, "Guardar", self.guardar).pack(anchor="e", padx=16, pady=10)

    def guardar(self):
        clave_banco = self.banco.get()[:3] if self.banco.get() else None
        try:
            self.empleados.registrar_forma_de_pago(self.id_empleado, self.metodo.get(), clave_banco,
                                                   self.clabe.get().strip(), self.titular.get(),
                                                   self.evidencia.get("1.0", tkinter.END))
        except ErrorDeNomina as error:
            self.error.configure(text=str(error))
            return
        self.al_guardar()
        self.destroy()
