"""
Mis recibos (CU-19): el autoservicio del trabajador. Ve sus recibos timbrados de los
últimos cinco años (lo que el SAT obliga a conservar), abre el PDF y guarda el XML.
"""
import os
import shutil
from tkinter import filedialog, messagebox

import customtkinter as ctk

from raya import ajustes
from raya.nomina import ErrorDeNomina, Nomina
from ventanas import estilo


class PantallaMisRecibos(ctk.CTkFrame):
    def __init__(self, contenedor, sesion):
        super().__init__(contenedor, fg_color="transparent")
        self.nomina = Nomina(sesion)
        estilo.encabezado(self, "Mis recibos", "Tus recibos de nómina timbrados de los últimos cinco años")
        barra = estilo.barra(self)
        estilo.boton(barra, "Guardar XML", self.guardar_xml, principal=False).pack(side="right", padx=4)
        estilo.boton(barra, "Abrir PDF", self.abrir_pdf).pack(side="right", padx=4)
        marco = estilo.tarjeta(self)
        marco.pack(fill="both", expand=True, padx=24, pady=(4, 16))
        self.tabla = estilo.tabla(marco, [
            ("del", "Del", 100, "center"), ("al", "Al", 100, "center"), ("pago", "Fecha de pago", 110, "center"),
            ("percepciones", "Percepciones", 120, "e"), ("deducciones", "Deducciones", 120, "e"),
            ("neto", "Neto", 120, "e"), ("uuid", "Folio fiscal (UUID)", 300, "w")], alto=16)
        self.tabla.bind("<Double-1>", lambda evento: self.abrir_pdf())
        self.rutas = {}
        try:
            filas = self.nomina.mis_recibos()
        except ErrorDeNomina as error:
            messagebox.showinfo("Mis recibos", str(error))
            return
        for id_cfdi, inicio, fin, pago, percepciones, deducciones, neto, uuid, pdf, xml in filas:
            self.rutas[id_cfdi] = (pdf, xml)
        estilo.llenar(self.tabla, [fila[:8] for fila in filas])

    def _elegido(self):
        id_cfdi = estilo.seleccionado(self.tabla)
        if id_cfdi is None:
            messagebox.showinfo("Mis recibos", "Selecciona un recibo de la lista.")
        return id_cfdi

    def abrir_pdf(self):
        id_cfdi = self._elegido()
        if id_cfdi:
            os.startfile(ajustes.ALMACEN / self.rutas[id_cfdi][0])

    def guardar_xml(self):
        id_cfdi = self._elegido()
        if not id_cfdi:
            return
        origen = ajustes.ALMACEN / self.rutas[id_cfdi][1]
        destino = filedialog.asksaveasfilename(defaultextension=".xml", initialfile=origen.name,
                                               filetypes=[("XML del CFDI", "*.xml")])
        if destino:
            shutil.copy2(origen, destino)
