"""
Pantalla de Incidencias: el supervisor captura (solo de sus áreas) y Recursos
Humanos aprueba o rechaza. Una incidencia rechazada no afecta el pago.
"""
import os
from datetime import date, timedelta
from tkinter import filedialog, messagebox

import customtkinter as ctk

from raya.checador import Checador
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

        # Registro electrónico de jornada: escáner QR + Excel (art. 132-XXXIV LFT)
        checador = estilo.barra(self)
        ctk.CTkLabel(checador, text="Checador:", text_color=estilo.GRIS).pack(side="left")
        estilo.boton(checador, "Importar Excel del escáner", self.importar_checador, principal=False,
                     ancho=200).pack(side="left", padx=4)
        estilo.boton(checador, "Proponer incidencias de la semana", self.proponer, principal=False,
                     ancho=240).pack(side="left", padx=4)
        estilo.boton(checador, "Imprimir gafetes QR", self.gafetes, principal=False, ancho=160).pack(side="left",
                                                                                                    padx=4)
        estilo.boton(checador, "Exportar registro de jornada", self.exportar_registro, principal=False,
                     ancho=210).pack(side="left", padx=4)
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

    # ------------------------------------------------------------------ checador
    def importar_checador(self):
        ruta = filedialog.askopenfilename(title="Archivo del escáner o del reloj checador",
                                          filetypes=[("Excel o CSV", "*.xlsx *.csv")])
        if not ruta:
            return
        try:
            resumen = Checador(self.sesion).importar(ruta)
        except ErrorDeNomina as error:
            messagebox.showwarning("Checador", str(error))
            return
        texto = f"Jornadas guardadas: {resumen['jornadas']}\nSin salida registrada: {resumen['abiertas']}"
        if resumen["desconocidos"]:
            texto += "\n\nCódigos que no son de tus áreas o no existen:\n" + ", ".join(resumen["desconocidos"])
        messagebox.showinfo("Checador", texto)

    def proponer(self):
        hoy = date.today()
        lunes = hoy - timedelta(days=hoy.weekday())
        try:
            propuestas = Checador(self.sesion).proponer_incidencias(lunes, hoy)
        except ErrorDeNomina as error:
            messagebox.showwarning("Checador", str(error))
            return
        if not propuestas:
            messagebox.showinfo("Checador", "El registro de jornada no muestra faltas, retardos ni horas extra "
                                            "pendientes de capturar esta semana.")
            return
        Propuestas(self, propuestas, self.incidencias, self.cargar)

    def gafetes(self):
        destino = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile="gafetes_qr.pdf",
                                               filetypes=[("PDF", "*.pdf")])
        if destino:
            cuantos = Checador(self.sesion).gafetes_pdf(destino)
            messagebox.showinfo("Checador", f"{cuantos} gafetes listos para imprimir en hoja carta.")
            os.startfile(destino)

    def exportar_registro(self):
        destino = filedialog.asksaveasfilename(defaultextension=".xlsx", initialfile="registro_de_jornada.xlsx",
                                               filetypes=[("Excel", "*.xlsx")])
        if destino:
            hoy = date.today()
            cuantos = Checador(self.sesion).exportar_registro(hoy - timedelta(days=31), hoy, destino)
            messagebox.showinfo("Checador", f"{cuantos} jornadas del último mes exportadas.")


class Propuestas(ctk.CTkToplevel):
    """Lo que el registro de jornada sugiere. El supervisor marca las que procedan y las captura."""

    def __init__(self, padre, propuestas, incidencias, al_terminar):
        super().__init__(padre)
        estilo.poner_icono(self)
        self.propuestas, self.incidencias, self.al_terminar = propuestas, incidencias, al_terminar
        self.title("Propuestas del checador")
        self.geometry("900x520")
        self.configure(fg_color=estilo.FONDO)
        self.transient(padre.winfo_toplevel())
        self.grab_set()
        ctk.CTkLabel(self, text="Selecciona las que procedan (Ctrl+clic para varias) y captúralas. "
                                "Recursos Humanos las aprobará después.", text_color=estilo.GRIS).pack(
            anchor="w", padx=16, pady=(12, 4))
        marco = estilo.tarjeta(self)
        marco.pack(fill="both", expand=True, padx=16, pady=4)
        self.tabla = estilo.tabla(marco, [("fecha", "Fecha", 95, "center"), ("empleado", "Trabajador", 230, "w"),
                                          ("tipo", "Incidencia", 110, "w"), ("cantidad", "Cantidad", 70, "e"),
                                          ("motivo", "Por qué", 330, "w")], alto=14)
        self.tabla.configure(selectmode="extended")
        estilo.llenar(self.tabla, [(i, p["fecha"], p["empleado"], p["tipo"], p["cantidad"], p["motivo"])
                                   for i, p in enumerate(propuestas)])
        estilo.boton(self, "Capturar seleccionadas", self.capturar, ancho=200).pack(anchor="e", padx=16, pady=10)

    def capturar(self):
        errores = []
        for iid in self.tabla.selection():
            p = self.propuestas[int(iid)]
            try:
                self.incidencias.capturar(p["id_empleado"], p["tipo"], p["fecha"], p["cantidad"],
                                          descripcion=f"Del checador: {p['motivo']}")
            except ErrorDeNomina as error:
                errores.append(f"{p['empleado']} {p['fecha']}: {error}")
        if errores:
            messagebox.showwarning("Checador", "\n".join(errores), parent=self)
        self.al_terminar()
        self.destroy()


class Captura(ctk.CTkToplevel):
    def __init__(self, padre, incidencias, al_guardar):
        super().__init__(padre)
        estilo.poner_icono(self)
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
