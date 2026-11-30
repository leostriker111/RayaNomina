"""Mis recibos: el empleado ve los recibos de sus semanas ya pagadas y abre el PDF."""
import os

import customtkinter as ctk

from pantallas import estilo
from raya import bd, consultas, documentos

COLUMNAS = [("numero", "Semana", 70, "izq"), ("fecha_inicio", "Desde", 110, "izq"), ("fecha_fin", "Hasta", 110, "izq"),
            ("fecha_pago", "Pago", 110, "izq"), ("total_percepciones", "Percepciones", 130, "der"),
            ("total_deducciones", "Deducciones", 130, "der"), ("neto", "Neto", 130, "der")]


class PantallaMisRecibos(ctk.CTkFrame):
    def __init__(self, padre, sesion, app):
        super().__init__(padre, fg_color="transparent")
        estilo.titulo(self, "Mis recibos", "Sus recibos de las semanas ya pagadas. Doble clic para abrir el PDF.").pack(anchor="w")
        self.filas = bd.consultar(consultas.MIS_RECIBOS, {"id_empleado": sesion.id_empleado})
        if not self.filas:
            ctk.CTkLabel(self, text="Todavía no tiene recibos pagados. Aparecerán aquí el día de pago.",
                         font=estilo.letra(14), text_color=estilo.TINTA_SUAVE).pack(anchor="w", pady=24)
            return
        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", pady=(18, 10))
        estilo.boton_principal(barra, "Abrir PDF", self.abrir).pack(side="right")
        marco, self.arbol = estilo.tabla(self, COLUMNAS, alto=16)
        marco.pack(fill="both", expand=True)
        estilo.llenar(self.arbol, self.filas, COLUMNAS)
        self.arbol.bind("<Double-1>", lambda _e: self.abrir())

    def abrir(self):
        fila = estilo.seleccionado(self.arbol, self.filas)
        if fila:
            os.startfile(documentos.recibo_pdf(fila["id_recibo"]))
