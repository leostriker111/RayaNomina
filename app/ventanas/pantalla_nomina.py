"""
Pantalla de Nómina: el ciclo de un periodo (diagrama de estados E1).

Arriba los periodos con su estado en color; abajo a la izquierda los recibos del
periodo elegido y a la derecha el desglose del recibo, con la FÓRMULA de cada
concepto (RF-CAL-09): así RH puede explicarle a un trabajador de dónde salió cada
peso. Las acciones de la barra cambian según el estado del periodo y el rol.
"""
import os
from datetime import date
from tkinter import messagebox

import customtkinter as ctk
import psycopg

from raya import ajustes
from raya.entrega import Entrega
from raya.nomina import ErrorDeNomina, Nomina
from ventanas import estilo

PERIODICIDAD = {"02": "Semanal", "04": "Quincenal", "99": "Extraordinaria"}

# estado del periodo -> (texto del botón, método, permiso)
ACCIONES = {
    "ABIERTO": [("Calcular", "calcular", "NOMINA_CALCULAR")],
    "RECHAZADO": [("Recalcular", "calcular", "NOMINA_CALCULAR")],
    "CALCULADO": [("Recalcular", "calcular", "NOMINA_CALCULAR"),
                  ("Enviar a autorización", "enviar", "NOMINA_CALCULAR")],
    "EN_AUTORIZACION": [("Autorizar pago", "autorizar", "NOMINA_AUTORIZAR"),
                        ("Rechazar", "rechazar", "NOMINA_AUTORIZAR")],
    "AUTORIZADO": [("Generar dispersión", "dispersar", "NOMINA_TIMBRAR")],
    "PAGADO": [("Timbrar y enviar recibos", "timbrar", "NOMINA_TIMBRAR")],
    "TIMBRADO": [("Cerrar periodo", "cerrar", "NOMINA_TIMBRAR")],
    "CERRADO": [],
}


class PantallaNomina(ctk.CTkFrame):
    def __init__(self, contenedor, sesion):
        super().__init__(contenedor, fg_color="transparent")
        self.sesion = sesion
        self.nomina = Nomina(sesion)
        self.entrega = Entrega(sesion) if sesion.puede("NOMINA_TIMBRAR") else None
        estilo.encabezado(self, "Nómina", "Calcular, autorizar, pagar, timbrar y entregar cada periodo")

        if sesion.puede("NOMINA_CALCULAR"):
            nuevos = estilo.barra(self)
            ctk.CTkLabel(nuevos, text="Abrir:", text_color=estilo.GRIS).pack(side="left")
            estilo.boton(nuevos, "Siguiente semana", lambda: self.abrir_periodo("02"), principal=False,
                         ancho=150).pack(side="left", padx=4)
            estilo.boton(nuevos, "Siguiente quincena", lambda: self.abrir_periodo("04"), principal=False,
                         ancho=150).pack(side="left", padx=4)
            estilo.boton(nuevos, "Aguinaldo o PTU", self.abrir_extraordinaria, principal=False,
                         ancho=150).pack(side="left", padx=4)

        self.barra = estilo.barra(self)
        self.resumen = ctk.CTkLabel(self.barra, text="Elige un periodo", text_color=estilo.GRIS)
        self.resumen.pack(side="left")
        # height=36: un CTkFrame vacío mide 200 px por omisión y abría un hueco en la barra
        self.botones = ctk.CTkFrame(self.barra, fg_color="transparent", height=36)
        self.botones.pack(side="right")

        arriba = estilo.tarjeta(self, height=170)
        arriba.pack(fill="x", padx=24, pady=(2, 8))
        self.tabla_periodos = estilo.tabla(arriba, [
            ("tipo", "Periodicidad", 110, "w"), ("numero", "Periodo", 90, "center"), ("inicio", "Del", 110, "center"),
            ("fin", "Al", 110, "center"), ("pago", "Pago", 110, "center"), ("estado", "Estado", 160, "center")], alto=5)
        self.tabla_periodos.bind("<<TreeviewSelect>>", lambda evento: self.elegir_periodo())

        abajo = ctk.CTkFrame(self, fg_color="transparent")
        abajo.pack(fill="both", expand=True, padx=24, pady=(0, 14))
        izquierda = estilo.tarjeta(abajo)
        izquierda.pack(side="left", fill="both", expand=True)
        self.tabla_recibos = estilo.tabla(izquierda, [
            ("numero", "No.", 70, "w"), ("nombre", "Trabajador", 210, "w"), ("area", "Área", 60, "center"),
            ("dias", "Días", 50, "center"), ("percepciones", "Percepciones", 105, "e"),
            ("deducciones", "Deducciones", 105, "e"), ("neto", "Neto", 105, "e")], alto=12)
        self.tabla_recibos.bind("<<TreeviewSelect>>", lambda evento: self.elegir_recibo())
        self.tabla_recibos.bind("<Double-1>", lambda evento: self.abrir_pdf())
        derecha = estilo.tarjeta(abajo, width=430)
        derecha.pack(side="left", fill="both", padx=(10, 0))
        derecha.pack_propagate(False)
        ctk.CTkLabel(derecha, text="Desglose del recibo", font=(estilo.LETRA, 14, "bold"),
                     text_color=estilo.TEXTO).pack(anchor="w", padx=12, pady=(10, 4))
        self.detalle = ctk.CTkTextbox(derecha, font=("Consolas", 10), wrap="word", fg_color=estilo.TARJETA)
        self.detalle.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.periodo_actual = None
        self.cargar_periodos()

    # ------------------------------------------------------------------ periodos
    def cargar_periodos(self):
        filas = []
        for p in self.nomina.periodos():
            tipo = PERIODICIDAD[p[1]]
            if p[1] == "99":
                tipo = {"AGUINALDO": "Aguinaldo", "PTU": "PTU"}[p[8]]
            filas.append((p[0], tipo, f"{p[3]}/{p[2]}", p[4], p[5], p[6], p[7]))
        estilo.llenar(self.tabla_periodos, filas, columna_estado=6)
        if self.periodo_actual and str(self.periodo_actual) in self.tabla_periodos.get_children():
            self.tabla_periodos.selection_set(str(self.periodo_actual))

    def elegir_periodo(self):
        self.periodo_actual = estilo.seleccionado(self.tabla_periodos)
        if self.periodo_actual is None:
            return
        estado = self.tabla_periodos.item(str(self.periodo_actual), "values")[5]
        empleados, percepciones, deducciones, neto, costo = self.nomina.resumen(self.periodo_actual)
        self.resumen.configure(text=f"{empleados} recibos · neto $ {neto:,.2f} · costo patronal $ {costo:,.2f} · "
                                    f"costo total $ {percepciones + costo:,.2f}")
        for hijo in self.botones.winfo_children():
            hijo.destroy()
        for texto, metodo, permiso in ACCIONES[estado]:
            if self.sesion.puede(permiso):
                estilo.boton(self.botones, texto, getattr(self, metodo), peligro=metodo == "rechazar",
                             ancho=190).pack(side="right", padx=4)
        recibos = self.nomina.recibos(self.periodo_actual)
        estilo.llenar(self.tabla_recibos, recibos)
        self.detalle.delete("1.0", "end")

    def elegir_recibo(self):
        id_recibo = estilo.seleccionado(self.tabla_recibos)
        if id_recibo is None:
            return
        self.detalle.delete("1.0", "end")
        titulos = {"PERCEPCION": "PERCEPCIONES", "OTRO_PAGO": "OTROS PAGOS", "DEDUCCION": "DEDUCCIONES",
                   "PATRONAL": "COSTO PATRONAL (no se descuenta)"}
        tipo_anterior = None
        for tipo, clave, nombre, gravado, exento, importe, detalle in self.nomina.conceptos_del_recibo(id_recibo):
            if tipo != tipo_anterior:
                self.detalle.insert("end", f"\n{titulos[tipo]}\n")
                tipo_anterior = tipo
            self.detalle.insert("end", f"  {nombre[:30]:<30}{importe:>11,.2f}\n")
            if exento:
                self.detalle.insert("end", f"     gravado {gravado:,.2f} · exento {exento:,.2f}\n")
            self.detalle.insert("end", f"     = {detalle}\n")

    def abrir_pdf(self):
        """Abre el PDF del recibo timbrado con el programa predeterminado de Windows."""
        id_recibo = estilo.seleccionado(self.tabla_recibos)
        with psycopg.connect(**ajustes.BASE_NOMINA) as conexion:
            fila = conexion.execute("SELECT a.ruta_relativa FROM cfdi c JOIN archivo a ON a.id_archivo = c.id_archivo_pdf "
                                    "WHERE c.id_recibo = %s AND c.estado = 'TIMBRADO'", (id_recibo,)).fetchone()
        if fila is None:
            messagebox.showinfo("Recibo", "Este recibo todavía no está timbrado.")
            return
        os.startfile(ajustes.ALMACEN / fila[0])

    # ------------------------------------------------------------------ acciones
    def _hacer(self, accion, mensaje_exito):
        try:
            resultado = accion()
        except ErrorDeNomina as error:
            messagebox.showwarning("Nómina", str(error))
            return None
        if mensaje_exito:
            messagebox.showinfo("Nómina", mensaje_exito if isinstance(mensaje_exito, str) else mensaje_exito(resultado))
        self.cargar_periodos()
        self.elegir_periodo()
        return resultado

    def abrir_periodo(self, periodicidad):
        try:
            self.periodo_actual = self.nomina.abrir_periodo(periodicidad)
        except ErrorDeNomina as error:
            messagebox.showwarning("Nómina", str(error))
            return
        self.cargar_periodos()
        self.elegir_periodo()

    def abrir_extraordinaria(self):
        datos = Extraordinaria(self).resultado
        if not datos:
            return
        try:
            self.periodo_actual = self.nomina.abrir_extraordinaria(*datos)
        except ErrorDeNomina as error:
            messagebox.showwarning("Nómina", str(error))
            return
        self.cargar_periodos()
        self.elegir_periodo()

    def calcular(self):
        def mensaje(avisos):
            if not avisos:
                return "Prenómina calculada sin avisos."
            return "Prenómina calculada. Revisa:\n\n" + "\n".join(avisos[:12])
        self._hacer(lambda: self.nomina.calcular(self.periodo_actual), mensaje)

    def enviar(self):
        self._hacer(lambda: self.nomina.enviar_a_autorizacion(self.periodo_actual), "Enviado a autorización.")

    def autorizar(self):
        if messagebox.askyesno("Autorizar", "Al autorizar, los recibos ya no se pueden recalcular. ¿Autorizar el pago?"):
            self._hacer(lambda: self.nomina.autorizar(self.periodo_actual), "Pago autorizado.")

    def rechazar(self):
        motivo = ctk.CTkInputDialog(title="Rechazar", text="¿Por qué se rechaza? (Nóminas lo verá)").get_input()
        if motivo:
            self._hacer(lambda: self.nomina.rechazar(self.periodo_actual, motivo), "Rechazado y regresado a Nóminas.")

    def dispersar(self):
        self._hacer(lambda: self.entrega.dispersar(self.periodo_actual),
                    lambda r: "Archivos de dispersión generados: " + ", ".join(f"{b} ({n})" for b, n in r.items()))

    def timbrar(self):
        contrasena = PedirContrasena(self).resultado
        if not contrasena:
            return

        def mensaje(r):
            texto = f"{r['timbrados']} recibos timbrados y enviados por correo."
            if r["rechazados"]:
                texto += "\n\nRechazados por el PAC:\n" + "\n".join(r["rechazados"][:8])
            return texto
        self.configure(cursor="watch")
        self.update()
        self._hacer(lambda: self.entrega.timbrar(self.periodo_actual, contrasena), mensaje)
        self.configure(cursor="")

    def cerrar(self):
        if messagebox.askyesno("Cerrar", "Un periodo cerrado queda de solo lectura. ¿Cerrar?"):
            self._hacer(lambda: self.entrega.cerrar(self.periodo_actual), "Periodo cerrado.")


class Extraordinaria(ctk.CTkToplevel):
    """
    Nómina extraordinaria: aguinaldo (antes del 20 de diciembre, art. 87 LFT) o PTU
    (a más tardar en mayo, art. 122 LFT; el monto es el 10 % de la renta gravable).
    """

    def __init__(self, padre):
        super().__init__(padre)
        estilo.poner_icono(self)
        self.resultado = None
        self.title("Nómina extraordinaria")
        self.geometry("400x330")
        self.transient(padre.winfo_toplevel())
        self.grab_set()
        ctk.CTkLabel(self, text="Tipo", text_color=estilo.GRIS).pack(anchor="w", padx=24, pady=(14, 0))
        self.clase = ctk.CTkSegmentedButton(self, values=["AGUINALDO", "PTU"], selected_color=estilo.AZUL)
        self.clase.set("AGUINALDO")
        self.clase.pack(anchor="w", padx=24)
        ctk.CTkLabel(self, text="Fecha de pago (AAAA-MM-DD)", text_color=estilo.GRIS).pack(anchor="w", padx=24,
                                                                                         pady=(10, 0))
        self.fecha = ctk.CTkEntry(self, width=200)
        self.fecha.insert(0, f"{date.today().year}-12-18")
        self.fecha.pack(anchor="w", padx=24)
        ctk.CTkLabel(self, text="Monto de PTU a repartir (solo PTU)", text_color=estilo.GRIS).pack(
            anchor="w", padx=24, pady=(10, 0))
        self.monto = ctk.CTkEntry(self, width=200, placeholder_text="10 % de la renta gravable")
        self.monto.pack(anchor="w", padx=24)
        self.error = ctk.CTkLabel(self, text="", text_color=estilo.ROJO, wraplength=340)
        self.error.pack(pady=4)
        estilo.boton(self, "Abrir", self.aceptar).pack(pady=6)
        self.wait_window()

    def aceptar(self):
        try:
            fecha = date.fromisoformat(self.fecha.get().strip())
        except ValueError:
            self.error.configure(text="La fecha va como AAAA-MM-DD.")
            return
        self.resultado = (self.clase.get(), fecha, self.monto.get().strip() or None)
        self.destroy()


class PedirContrasena(ctk.CTkToplevel):
    """Cuadro para la contraseña de la llave del CSD: se usa y se olvida (RNF-03)."""

    def __init__(self, padre):
        super().__init__(padre)
        estilo.poner_icono(self)
        self.resultado = None
        self.title("Contraseña del CSD")
        self.geometry("380x190")
        self.transient(padre.winfo_toplevel())
        self.grab_set()
        ctk.CTkLabel(self, text="Contraseña de la llave privada (.key) del CSD:\n(no se guarda)").pack(pady=(18, 8))
        self.campo = ctk.CTkEntry(self, width=260, show="•")
        self.campo.pack()
        self.campo.focus()
        estilo.boton(self, "Timbrar", self.aceptar).pack(pady=14)
        self.wait_window()

    def aceptar(self):
        self.resultado = self.campo.get()
        self.destroy()
