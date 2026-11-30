"""
Nómina semanal: abrir, calcular, autorizar, pagar. Los botones que aparecen dependen del
estado de la semana elegida y del rol de quien entró.
"""
import os

import customtkinter as ctk

from pantallas import estilo
from raya import bd, consultas, documentos, nomina

SEMANAS = [("numero", "Semana", 70, "izq"), ("fecha_inicio", "Desde", 100, "izq"), ("fecha_fin", "Hasta", 100, "izq"),
           ("fecha_pago", "Pago", 100, "izq"), ("estado", "Estado", 110, "izq"), ("recibos", "Recibos", 80, "der"),
           ("neto", "Neto", 130, "der")]
RECIBOS = [("numero_empleado", "Número", 80, "izq"), ("empleado", "Empleado", 220, "izq"), ("area", "Área", 120, "izq"),
           ("dias_pagados", "Días", 70, "der"), ("total_percepciones", "Percepciones", 120, "der"),
           ("total_deducciones", "Deducciones", 120, "der"), ("neto", "Neto", 120, "der")]


class PantallaNomina(ctk.CTkFrame):
    def __init__(self, padre, sesion, app):
        super().__init__(padre, fg_color="transparent")
        self.sesion = sesion
        cabeza = ctk.CTkFrame(self, fg_color="transparent")
        cabeza.pack(fill="x")
        estilo.titulo(cabeza, "Nómina semanal", "Abierta → calculada → autorizada → pagada. Cada paso lo da un rol distinto.").pack(side="left")
        if sesion.puede("calcular"):
            estilo.boton_secundario(cabeza, "Abrir la siguiente semana", self.abrir_semana).pack(side="right")

        marco, self.arbol_semanas = estilo.tabla(self, SEMANAS, alto=5)
        marco.pack(fill="x", pady=(18, 12))
        self.arbol_semanas.bind("<<TreeviewSelect>>", lambda _e: self.mostrar_semana())

        self.barra = ctk.CTkFrame(self, fg_color="transparent")
        self.barra.pack(fill="x", pady=(0, 8))
        self.nota = ctk.CTkLabel(self, text="", font=estilo.letra(12), text_color=estilo.TINTA_SUAVE, justify="left", wraplength=900)
        self.nota.pack(anchor="w", pady=(0, 6))
        marco, self.arbol_recibos = estilo.tabla(self, RECIBOS, alto=11)
        marco.pack(fill="both", expand=True)
        self.arbol_recibos.bind("<Double-1>", lambda _e: self.ver_recibo())
        self.cargar()

    def cargar(self, elegir=None):
        self.semanas = bd.consultar(consultas.LISTAR_SEMANAS)
        estilo.llenar(self.arbol_semanas, self.semanas, SEMANAS, estado_de="estado")
        if self.semanas:
            indice = next((i for i, s in enumerate(self.semanas) if s["id_periodo"] == elegir), 0)
            self.arbol_semanas.selection_set(str(indice))
        else:
            self.mostrar_semana()

    def mostrar_semana(self):
        for hijo in self.barra.winfo_children():
            hijo.destroy()
        s = estilo.seleccionado(self.arbol_semanas, self.semanas)
        self.semana = s
        if s is None:
            self.nota.configure(text="Todavía no hay semanas. Use «Abrir la siguiente semana».")
            self.recibos = []
            estilo.llenar(self.arbol_recibos, [], RECIBOS)
            return
        estado, puede = s["estado"], self.sesion.puede
        acciones = []
        if estado in ("ABIERTO", "CALCULADO") and puede("calcular"):
            acciones.append(("Calcular" if estado == "ABIERTO" else "Volver a calcular", self.calcular, estado == "ABIERTO"))
        if estado == "CALCULADO" and puede("calcular"):
            acciones.append(("Reabrir para corregir", self.reabrir, False))
        if estado == "CALCULADO" and puede("autorizar"):
            acciones.append(("Autorizar", self.autorizar, True))
            acciones.append(("Rechazar", self.rechazar, False))
        if estado == "AUTORIZADO" and puede("pagar"):
            acciones.append(("Pagar y timbrar", self.pagar, True))
        for texto, comando, principal in acciones:
            boton = (estilo.boton_principal if principal else estilo.boton_secundario)(self.barra, texto, comando)
            boton.pack(side="left", padx=(0, 8))
        estilo.boton_secundario(self.barra, "Ver recibo", self.ver_recibo).pack(side="right")
        if estado == "PAGADO":
            estilo.boton_secundario(self.barra, "Abrir carpeta de recibos", self.abrir_carpeta).pack(side="right", padx=(0, 8))

        notas = {"ABIERTO": "Semana abierta: se capturan y revisan incidencias. Al calcular se generan los recibos.",
                 "CALCULADO": "Calculada: Dirección revisa los totales y la autoriza o la rechaza.",
                 "AUTORIZADO": "Autorizada: los recibos ya no se pueden cambiar (lo impide la base). Falta pagar y timbrar.",
                 "PAGADO": "Pagada y timbrada: recibos en PDF, archivos del banco y correos en la carpeta salidas."}
        texto = notas[estado]
        if s["motivo_rechazo"]:
            texto += f"\nDirección la regresó: {s['motivo_rechazo']}"
        por_area = bd.consultar(consultas.NOMINA_POR_AREA, {"id_periodo": s["id_periodo"]})
        if por_area:
            texto += "\nPor área: " + " · ".join(f"{a['area']} {a['empleados']} pers. ${a['neto']:,.2f}" for a in por_area)
        self.nota.configure(text=texto)
        self.recibos = bd.consultar(consultas.RECIBOS_DE_LA_SEMANA, {"id_periodo": s["id_periodo"]})
        estilo.llenar(self.arbol_recibos, self.recibos, RECIBOS)

    # ------------------------------------------------------------------ pasos

    def hacer(self, accion, exito=None):
        try:
            resultado = accion()
        except nomina.ErrorDeNomina as e:
            estilo.error(str(e))
            return
        except Exception as e:
            estilo.error(bd.mensaje_de_error(e))
            return
        if exito:
            exito(resultado)
        self.cargar(elegir=self.semana["id_periodo"] if self.semana else None)

    def abrir_semana(self):
        self.hacer(lambda: nomina.abrir_siguiente_semana(self.sesion.id_usuario))
        self.cargar()

    def calcular(self):
        def avisos(lista):
            if lista:
                estilo.avisar("Semana calculada con avisos", "\n".join(lista[:20]) + ("\n…" if len(lista) > 20 else ""))
        self.hacer(lambda: nomina.calcular(self.semana["id_periodo"], self.sesion.id_usuario), avisos)

    def reabrir(self):
        if estilo.confirmar("¿Reabrir la semana? Se borran los recibos calculados y hay que volver a calcular."):
            self.hacer(lambda: nomina.reabrir(self.semana["id_periodo"], self.sesion.id_usuario))

    def autorizar(self):
        total = sum(r["neto"] for r in self.recibos)
        if estilo.confirmar(f"¿Autorizar la semana {self.semana['numero']}?\n{len(self.recibos)} recibos, neto ${total:,.2f}.\n"
                            "Después ya no se podrán cambiar."):
            self.hacer(lambda: nomina.autorizar(self.semana["id_periodo"], self.sesion.id_usuario))

    def rechazar(self):
        motivo = estilo.pedir_texto("Rechazar la semana", "¿Qué hay que corregir? (lo verá Nóminas)")
        if motivo:
            self.hacer(lambda: nomina.reabrir(self.semana["id_periodo"], self.sesion.id_usuario, motivo))

    def pagar(self):
        if estilo.confirmar("¿Pagar y timbrar? Se genera el PDF de cada recibo, el archivo para el banco y un correo por persona."):
            self.hacer(lambda: nomina.pagar(self.semana["id_periodo"], self.sesion.id_usuario),
                       lambda carpeta: estilo.avisar("Semana pagada", f"Recibos en:\n{carpeta}"))

    def ver_recibo(self):
        fila = estilo.seleccionado(self.arbol_recibos, self.recibos)
        if fila is None:
            estilo.avisar("Elija un recibo", "Seleccione un renglón de la tabla de abajo.")
            return
        VentanaRecibo(self, fila["id_recibo"])

    def abrir_carpeta(self):
        carpeta = documentos.config.RECIBOS_PDF / f"{self.semana['anio']}-{self.semana['numero']:02d}"
        if carpeta.exists():
            os.startfile(carpeta)


class VentanaRecibo(ctk.CTkToplevel):
    """Los renglones de un recibo con la cuenta de cada uno."""
    COLUMNAS = [("clave_sat", "SAT", 50, "izq"), ("nombre", "Concepto", 200, "izq"), ("importe", "Importe", 100, "der"),
                ("importe_exento", "Exento", 90, "der"), ("detalle", "Cómo se calculó", 800, "izq")]

    def __init__(self, padre, id_recibo):
        super().__init__(padre)
        self.id_recibo = id_recibo
        r = bd.consultar_uno(consultas.RECIBO_COMPLETO, {"id_recibo": id_recibo})
        self.title(f"Recibo {r['numero_empleado']} · semana {r['numero']}")
        self.configure(fg_color=estilo.HOJA)
        self.geometry("1280x460")
        self.transient(padre.winfo_toplevel())
        ctk.CTkLabel(self, text=f"{r['numero_empleado']} {r['empleado']}", font=estilo.letra(18, "bold"),
                     text_color=estilo.TINTA).pack(anchor="w", padx=24, pady=(18, 0))
        ctk.CTkLabel(self, text=f"{r['puesto']} · {r['area']} · {r['dias_pagados']:.4f} días · salario {r['salario_diario']:,.2f} · "
                                f"SBC {r['sbc']:,.2f}", font=estilo.letra(12), text_color=estilo.TINTA_SUAVE).pack(anchor="w", padx=24)
        renglones = bd.consultar(consultas.RENGLONES_DEL_RECIBO, {"id_recibo": id_recibo})
        marco, arbol = estilo.tabla(self, self.COLUMNAS, alto=8)
        marco.pack(fill="both", expand=True, padx=24, pady=12)
        estilo.llenar(arbol, renglones, self.COLUMNAS)
        pie = ctk.CTkFrame(self, fg_color="transparent")
        pie.pack(fill="x", padx=24, pady=(0, 18))
        ctk.CTkLabel(pie, text=f"Neto ${r['neto']:,.2f}", font=estilo.letra(16, "bold"), text_color=estilo.TINTA).pack(side="left")
        estilo.boton_principal(pie, "Abrir PDF", self.pdf).pack(side="right")

    def pdf(self):
        os.startfile(documentos.recibo_pdf(self.id_recibo))
