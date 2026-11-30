"""
Consultas: las consultas útiles de consultas.CONSULTAS_UTILES. Se elige una, se ve para qué
sirve y su SQL tal cual, y se corre. Solo leen: no cambian nada.
"""
import customtkinter as ctk

from pantallas import estilo
from raya import bd, consultas


class PantallaConsultas(ctk.CTkFrame):
    def __init__(self, padre, sesion, app):
        super().__init__(padre, fg_color="transparent")
        estilo.titulo(self, "Consultas", "Preguntas frecuentes a la base, con su SQL a la vista para aprender de ellas.").pack(anchor="w")
        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", pady=(18, 8))
        self.menu = ctk.CTkOptionMenu(barra, values=[c[0] for c in consultas.CONSULTAS_UTILES], width=380,
                                      command=lambda _v: self.mostrar(), fg_color="#FFFFFF", button_color=estilo.COSTURA,
                                      text_color=estilo.TINTA, font=estilo.letra(13), dropdown_font=estilo.letra(13))
        self.menu.pack(side="left")
        estilo.boton_principal(barra, "Ejecutar", self.ejecutar).pack(side="left", padx=10)
        self.para_que = ctk.CTkLabel(self, text="", font=estilo.letra(13), text_color=estilo.TINTA, wraplength=900, justify="left")
        self.para_que.pack(anchor="w", pady=(4, 6))
        self.sql = ctk.CTkTextbox(self, height=130, font=ctk.CTkFont(family="Consolas", size=12), fg_color=estilo.HOJA,
                                  border_color=estilo.COSTURA, border_width=1, text_color=estilo.TINTA)
        self.sql.pack(fill="x")
        self.resultado = ctk.CTkFrame(self, fg_color="transparent")
        self.resultado.pack(fill="both", expand=True, pady=(12, 0))
        self.mostrar()

    def actual(self):
        return next(c for c in consultas.CONSULTAS_UTILES if c[0] == self.menu.get())

    def mostrar(self):
        _, para_que, sql = self.actual()
        self.para_que.configure(text=para_que)
        self.sql.configure(state="normal")
        self.sql.delete("1.0", "end")
        self.sql.insert("1.0", sql)
        self.sql.configure(state="disabled")
        for hijo in self.resultado.winfo_children():
            hijo.destroy()

    def ejecutar(self):
        for hijo in self.resultado.winfo_children():
            hijo.destroy()
        try:
            filas = bd.consultar(self.actual()[2])
        except Exception as e:
            estilo.error(bd.mensaje_de_error(e))
            return
        if not filas:
            ctk.CTkLabel(self.resultado, text="La consulta no regresó renglones.", font=estilo.letra(13),
                         text_color=estilo.TINTA_SUAVE).pack(anchor="w")
            return
        columnas = [(c, c.replace("_", " ").capitalize(), 130,
                     "der" if isinstance(filas[0][c], (int, float)) or type(filas[0][c]).__name__ == "Decimal" else "izq")
                    for c in filas[0].keys()]
        marco, arbol = estilo.tabla(self.resultado, columnas, alto=10)
        marco.pack(fill="both", expand=True)
        estilo.llenar(arbol, filas, columnas)
        ctk.CTkLabel(self.resultado, text=f"{len(filas)} renglón(es)", font=estilo.letra(12),
                     text_color=estilo.TINTA_SUAVE).pack(anchor="w", pady=(6, 0))
