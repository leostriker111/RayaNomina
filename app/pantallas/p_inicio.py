"""
Inicio: en qué paso va la semana y qué le toca hacer a quien entró.
"""
import customtkinter as ctk

from pantallas import estilo
from raya import bd, consultas

PASOS = [("ABIERTO", "Capturar y revisar incidencias"), ("CALCULADO", "Revisar el cálculo y autorizar"),
         ("AUTORIZADO", "Pagar y timbrar"), ("PAGADO", "Semana cerrada")]

# Qué le toca a cada rol en cada estado: (texto, pantalla a la que lleva)
SIGUIENTE = {
    ("ABIERTO", "SUPERVISOR"): ("Capture las faltas, incapacidades y horas extra de su gente.", "Incidencias"),
    ("ABIERTO", "RH"): ("Revise las incidencias capturadas: apruébelas o recháselas.", "Incidencias"),
    ("ABIERTO", "NOMINAS"): ("Cuando RH termine de revisar, calcule la semana.", "Nómina semanal"),
    ("CALCULADO", "DIRECCION"): ("La semana está calculada: revise los totales y autorícela o recházela.", "Nómina semanal"),
    ("CALCULADO", "NOMINAS"): ("Esperando la autorización de Dirección.", "Nómina semanal"),
    ("AUTORIZADO", "NOMINAS"): ("Dirección autorizó: pague y timbre los recibos.", "Nómina semanal"),
}


class PantallaInicio(ctk.CTkFrame):
    def __init__(self, padre, sesion, app):
        super().__init__(padre, fg_color="transparent")
        self.app = app
        estilo.titulo(self, f"Buen día, {sesion.nombre.split()[0]}", "Así va la nómina de esta semana.").pack(anchor="w")

        semanas = bd.consultar(consultas.LISTAR_SEMANAS)
        if not semanas:
            ctk.CTkLabel(self, text="Todavía no hay ninguna semana. Nóminas abre la primera desde «Nómina semanal».",
                         font=estilo.letra(14), text_color=estilo.TINTA_SUAVE).pack(anchor="w", pady=24)
            return
        # La semana "en curso": la más antigua que no está pagada; si todas lo están, la última
        en_curso = next((s for s in reversed(semanas) if s["estado"] != "PAGADO"), semanas[0])

        hoja = ctk.CTkFrame(self, fg_color=estilo.HOJA, border_color=estilo.COSTURA, border_width=1, corner_radius=8)
        hoja.pack(fill="x", pady=(24, 0))
        ctk.CTkLabel(hoja, text=f"Semana {en_curso['numero']} de {en_curso['anio']}", font=estilo.letra(18, "bold"),
                     text_color=estilo.TINTA).pack(anchor="w", padx=28, pady=(22, 0))
        ctk.CTkLabel(hoja, text=f"del {en_curso['fecha_inicio']:%d/%m/%Y} al {en_curso['fecha_fin']:%d/%m/%Y} · "
                                f"se paga el {en_curso['fecha_pago']:%d/%m/%Y}",
                     font=estilo.letra(13), text_color=estilo.TINTA_SUAVE).pack(anchor="w", padx=28)

        # Los cuatro pasos de la semana, con el actual resaltado
        fila = ctk.CTkFrame(hoja, fg_color="transparent")
        fila.pack(fill="x", padx=28, pady=(20, 6))
        actual = [p[0] for p in PASOS].index(en_curso["estado"])
        for i, (estado, texto) in enumerate(PASOS):
            hecho, aqui = i < actual, i == actual
            color = estilo.LADRILLO if aqui else (estilo.TINTA if hecho else estilo.TINTA_SUAVE)
            paso = ctk.CTkFrame(fila, fg_color="transparent")
            paso.pack(side="left", expand=True, fill="x")
            ctk.CTkFrame(paso, height=3, corner_radius=0,
                         fg_color=estilo.LADRILLO if aqui else (estilo.TINTA if hecho else estilo.COSTURA)).pack(fill="x", padx=(0, 8))
            ctk.CTkLabel(paso, text=f"{i + 1}. {estilo.NOMBRE_DE_ESTADO[estado]}", font=estilo.letra(13, "bold" if aqui else "normal"),
                         text_color=color).pack(anchor="w", pady=(6, 0))
            ctk.CTkLabel(paso, text=texto, font=estilo.letra(12), text_color=estilo.TINTA_SUAVE).pack(anchor="w")

        if en_curso["motivo_rechazo"]:
            ctk.CTkLabel(hoja, text=f"Dirección la regresó: {en_curso['motivo_rechazo']}", font=estilo.letra(13),
                         text_color=estilo.ROJO, wraplength=760, justify="left").pack(anchor="w", padx=28, pady=(8, 0))

        pendientes = bd.consultar_uno(consultas.CONTAR_INCIDENCIAS_SIN_REVISAR, {"id_periodo": en_curso["id_periodo"]})["count"]
        datos = [("Recibos", str(en_curso["recibos"]) if en_curso["recibos"] else "sin calcular"),
                 ("Neto de la semana", f"${en_curso['neto']:,.2f}" if en_curso["recibos"] else "—"),
                 ("Incidencias por revisar", str(pendientes))]
        tabla = ctk.CTkFrame(hoja, fg_color="transparent")
        tabla.pack(fill="x", padx=28, pady=(16, 0))
        for etiqueta, valor in datos:
            r = ctk.CTkFrame(tabla, fg_color="transparent")
            r.pack(fill="x", pady=2)
            ctk.CTkLabel(r, text=etiqueta, font=estilo.letra(13), text_color=estilo.TINTA_SUAVE, width=220, anchor="w").pack(side="left")
            ctk.CTkLabel(r, text=valor, font=estilo.letra(13, "bold"), text_color=estilo.TINTA).pack(side="left")

        siguiente = SIGUIENTE.get((en_curso["estado"], sesion.rol))
        pie = ctk.CTkFrame(hoja, fg_color="transparent")
        pie.pack(fill="x", padx=28, pady=(20, 24))
        if siguiente:
            ctk.CTkLabel(pie, text=siguiente[0], font=estilo.letra(14), text_color=estilo.TINTA).pack(side="left")
            estilo.boton_principal(pie, f"Ir a {siguiente[1]}", lambda: self.app.ir_a(siguiente[1])).pack(side="right")
        else:
            ctk.CTkLabel(pie, text="No hay nada pendiente para usted en este paso.", font=estilo.letra(14),
                         text_color=estilo.TINTA_SUAVE).pack(side="left")
