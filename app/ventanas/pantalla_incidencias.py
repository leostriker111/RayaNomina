"""
Pantalla de Incidencias: el supervisor captura (solo de sus áreas) y Recursos
Humanos aprueba o rechaza. Una incidencia rechazada no afecta el pago.
"""
from datetime import date
from tkinter import messagebox

import customtkinter as ctk

from raya.incidencias import Incidencias
from raya.nomina import ErrorDeNomina
from ventanas import estilo


class PantallaIncidencias(ctk.CTkFrame):
    def __init__(self, contenedor, sesion):
        super().__init__(contenedor, fg_color="transparent")
        self.sesion = sesion
        self.incidencias = Incidencias(sesion)
        descripcion = ("Revisa y aprueba lo que capturan los supervisores" if sesion.puede("INCIDENCIAS_APROBAR")
                       else "Reporta faltas, retardos, horas extra, incapacidades y daños de tu área")
        estilo.encabezado(self, "Incidencias", descripcion)
        barra = estilo.barra(self)
        self.pendientes = ctk.CTkCheckBox(barra, text="Solo pendientes de aprobar", command=self.cargar)
        self.pendientes.pack(side="left")
        if sesion.puede("INCIDENCIAS_APROBAR"):
            estilo.boton(barra, "Rechazar", self.rechazar, peligro=True).pack(side="right", padx=4)
            estilo.boton(barra, "Aprobar", self.aprobar).pack(side="right", padx=4)
        estilo.boton(barra, "+ Capturar", self.capturar, principal=not sesion.puede("INCIDENCIAS_APROBAR")).pack(
            side="right", padx=4)
        marco = estilo.tarjeta(self)
        marco.pack(fill="both", expand=True, padx=24, pady=(4, 16))
        self.tabla = estilo.tabla(marco, [
            ("fecha", "Fecha", 95, "center"), ("numero", "No.", 70, "w"), ("nombre", "Trabajador", 220, "w"),
            ("tipo", "Incidencia", 190, "w"), ("cantidad", "Cantidad", 80, "e"), ("unidad", "Unidad", 70, "center"),
            ("monto", "Monto", 100, "e"), ("estado", "Estado", 100, "center"), ("descripcion", "Descripción", 300, "w")],
            alto=18)
        self.cargar()

    def cargar(self):
        estilo.llenar(self.tabla, self.incidencias.listar(bool(self.pendientes.get())), columna_estado=8)

    def aprobar(self):
        self._revisar(True)

    def rechazar(self):
        self._revisar(False)

    def _revisar(self, aprobar):
        id_incidencia = estilo.seleccionado(self.tabla)
        if id_incidencia is None:
            messagebox.showinfo("Incidencias", "Selecciona una incidencia.")
            return
        comentario = ""
        if not aprobar:
            comentario = ctk.CTkInputDialog(title="Rechazar", text="Motivo del rechazo:").get_input() or ""
        try:
            self.incidencias.revisar(id_incidencia, aprobar, comentario)
        except ErrorDeNomina as error:
            messagebox.showwarning("Incidencias", str(error))
        self.cargar()

    def capturar(self):
        Captura(self, self.incidencias, self.cargar)


class Captura(ctk.CTkToplevel):
    def __init__(self, padre, incidencias, al_guardar):
        super().__init__(padre)
        self.incidencias, self.al_guardar = incidencias, al_guardar
        self.title("Capturar incidencia")
        self.geometry("520x520")
        self.configure(fg_color=estilo.FONDO)
        self.transient(padre.winfo_toplevel())
        self.grab_set()
        self.empleados = incidencias.empleados_que_puedo_reportar()
        self.tipos = incidencias.tipos()
        marco = estilo.tarjeta(self)
        marco.pack(fill="both", expand=True, padx=16, pady=16)

        def etiqueta(texto):
            ctk.CTkLabel(marco, text=texto, text_color=estilo.GRIS).pack(anchor="w", padx=16, pady=(8, 0))

        etiqueta("Trabajador (solo los de tus áreas)")
        self.empleado = ctk.CTkComboBox(marco, width=440, values=[n for _, n in self.empleados], state="readonly")
        self.empleado.pack(anchor="w", padx=16)
        etiqueta("Incidencia")
        self.tipo = ctk.CTkComboBox(marco, width=440, values=[f"{t[1]} ({t[2].lower()})" for t in self.tipos],
                                    state="readonly")
        self.tipo.pack(anchor="w", padx=16)
        etiqueta("Fecha (AAAA-MM-DD) · cantidad · monto en pesos (ventas o daño)")
        fila = ctk.CTkFrame(marco, fg_color="transparent")
        fila.pack(anchor="w", padx=16)
        self.fecha = ctk.CTkEntry(fila, width=140)
        self.fecha.insert(0, date.today().isoformat())
        self.fecha.pack(side="left")
        self.cantidad = ctk.CTkEntry(fila, width=90, placeholder_text="1")
        self.cantidad.pack(side="left", padx=8)
        self.monto = ctk.CTkEntry(fila, width=120, placeholder_text="monto")
        self.monto.pack(side="left")
        etiqueta("Folio del IMSS (solo incapacidad)")
        self.folio = ctk.CTkEntry(marco, width=200)
        self.folio.pack(anchor="w", padx=16)
        etiqueta("Descripción")
        self.descripcion = ctk.CTkEntry(marco, width=440)
        self.descripcion.pack(anchor="w", padx=16)
        self.error = ctk.CTkLabel(marco, text="", text_color=estilo.ROJO, wraplength=440)
        self.error.pack(anchor="w", padx=16, pady=6)
        estilo.boton(marco, "Guardar", self.guardar).pack(anchor="e", padx=16, pady=8)

    def guardar(self):
        try:
            id_empleado = next(i for i, n in self.empleados if n == self.empleado.get())
            indice = [f"{t[1]} ({t[2].lower()})" for t in self.tipos].index(self.tipo.get())
        except (StopIteration, ValueError):
            self.error.configure(text="Elige trabajador e incidencia.")
            return
        try:
            self.incidencias.capturar(id_empleado, self.tipos[indice][0], self.fecha.get(), self.cantidad.get() or "1",
                                      self.monto.get() or None, self.folio.get() or None,
                                      "02" if self.tipos[indice][0] == "INCAPACIDAD" else None, self.descripcion.get())
        except ErrorDeNomina as error:
            self.error.configure(text=str(error))
            return
        self.al_guardar()
        self.destroy()
