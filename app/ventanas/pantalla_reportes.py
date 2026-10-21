"""
Pantalla de Reportes: el costo real de cada periodo por centro de costo, y su Excel.
"""
from tkinter import filedialog, messagebox

import customtkinter as ctk

from raya.nomina import Nomina
from raya.reportes import Reportes
from ventanas import estilo


class PantallaReportes(ctk.CTkFrame):
    def __init__(self, contenedor, sesion):
        super().__init__(contenedor, fg_color="transparent")
        self.reportes = Reportes(sesion)
        self.periodos = Nomina(sesion).periodos()
        estilo.encabezado(self, "Reportes", "Costo de la nómina por centro de costo: lo que necesita Finanzas")
        barra = estilo.barra(self)
        ctk.CTkLabel(barra, text="Periodo").pack(side="left")
        etiquetas = [f"{'Semana' if p[1] == '02' else 'Quincena'} {p[3]}/{p[2]} · {p[7]}" for p in self.periodos]
        self.periodo = ctk.CTkComboBox(barra, width=280, values=etiquetas, state="readonly",
                                       command=lambda valor: self.cargar())
        self.periodo.pack(side="left", padx=8)
        estilo.boton(barra, "Exportar a Excel", self.exportar, principal=False, ancho=150).pack(side="right")
        marco = estilo.tarjeta(self)
        marco.pack(fill="both", expand=True, padx=24, pady=(4, 6))
        self.tabla = estilo.tabla(marco, [
            ("area", "Centro de costo", 220, "w"), ("empleados", "Empleados", 90, "center"),
            ("percepciones", "Percepciones", 130, "e"), ("deducciones", "Deducciones", 130, "e"),
            ("neto", "Neto pagado", 130, "e"), ("patronal", "Costo patronal", 130, "e"), ("total", "Costo total", 140, "e")])
        self.total = ctk.CTkLabel(self, text="", font=(estilo.LETRA, 14, "bold"), text_color=estilo.AZUL)
        self.total.pack(anchor="e", padx=28, pady=(0, 16))
        if etiquetas:
            self.periodo.set(etiquetas[0])
            self.cargar()

    def _id_periodo(self):
        etiquetas = self.periodo.cget("values")
        return self.periodos[list(etiquetas).index(self.periodo.get())][0]

    def cargar(self):
        filas = self.reportes.costo_por_area(self._id_periodo())
        estilo.llenar(self.tabla, [(i,) + tuple(f) for i, f in enumerate(filas)])
        total = sum(f[6] for f in filas)
        self.total.configure(text=f"Costo total del periodo: $ {total:,.2f}")

    def exportar(self):
        destino = filedialog.asksaveasfilename(defaultextension=".xlsx", initialfile=f"costo_periodo_{self._id_periodo()}.xlsx",
                                               filetypes=[("Excel", "*.xlsx")])
        if destino:
            self.reportes.exportar_costo(self._id_periodo(), destino)
            messagebox.showinfo("Reportes", f"Guardado en {destino}")
