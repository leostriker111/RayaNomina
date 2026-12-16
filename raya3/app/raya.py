"""
Raya 3.0 · lo que hace cada botón de las pantallas.

    python raya3/app/raya.py

Cómo está armado (tres piezas):
    rayaui.py  las pantallas. Las GENERA Pygubu Designer a partir de raya.ui; no se edita a mano.
    raya.py    este archivo: la clase Raya hereda las pantallas y les pone el comportamiento.
    datos.py   el SQL. nomina.py: el cálculo del pago. recibo_pdf.py: el recibo en PDF.

Tres pestañas:
    Empleados  CRUD con filtros por nombre, área, puesto y estatus (baja lógica, nunca se borra)
    Puestos    CRUD con filtros por nombre y área; cada puesto dice qué prestaciones otorga
    Nómina     generar la nómina de una semana, ver cada pago con su detalle, sacar los
               recibos en PDF, marcarla como pagada y sacar un respaldo .sql con todo
"""
from datetime import date, timedelta
from decimal import Decimal
from tkinter import filedialog, messagebox
import os
import tkinter as tk
import tkinter.ttk as ttk

import psycopg

import datos
import rayaui as baseui
import recibo_pdf

TODAS = "(todas)"
TODOS = "(todos)"

# Las cajas de texto del formulario de empleado; cada una se llama ent_<columna de la tabla>
CAJAS_EMPLEADO = ("numero_empleado", "nombres", "primer_apellido", "segundo_apellido", "fecha_nacimiento",
                  "rfc", "curp", "nss", "correo", "calle", "numero_exterior", "numero_interior", "colonia",
                  "codigo_postal", "municipio", "entidad", "fecha_ingreso", "salario_diario", "clabe")


class Raya(baseui.RayaUI):
    def __init__(self, master=None):
        super().__init__(master)
        ttk.Style(self.ventana).theme_use("clam")
        # Las barras de desplazamiento se dibujan en el diseñador, pero se conectan aquí
        for tabla, barra in ((self.tree_empleados, self.tree_empleados_barra),
                             (self.tree_puestos, self.tree_puestos_barra),
                             (self.tree_pagos, self.tree_pagos_barra)):
            tabla.configure(yscrollcommand=barra.set)
            barra.configure(command=tabla.yview)

        self.id_empleado_elegido = None     # None = el formulario es para un empleado NUEVO
        self.id_puesto_elegido = None
        self.semanas = {}                   # texto de la lista de semanas -> su lunes
        try:
            self.cargar_catalogos()
            self.on_quitar_filtros_empleados()
            self.on_quitar_filtros_puestos()
            self.on_nuevo_empleado()
            self.on_nuevo_puesto()
            self.cargar_semanas()
        except psycopg.OperationalError as error:
            messagebox.showerror("Raya", "No me pude conectar a la base raya3.\n"
                                 "¿PostgreSQL está encendido y la base creada (crear_base.ps1 -Demo)?\n\n"
                                 + str(error).splitlines()[0])

    # =========================================================================
    #  Utilidades de los formularios
    # =========================================================================

    @staticmethod
    def texto(entrada):
        """Lo que se escribió en una caja, sin espacios sobrantes; None si quedó vacía
        (así la base guarda NULL y no una cadena vacía, que sus reglas rechazan)."""
        valor = entrada.get().strip()
        return valor or None

    @staticmethod
    def poner(entrada, valor):
        entrada.delete(0, tk.END)
        if valor is not None:
            entrada.insert(0, str(valor))

    @staticmethod
    def dinero(valor):
        return f"{valor:,.2f}"

    @staticmethod
    def llenar_tabla(tabla, filas):
        """Vacía un Treeview y lo llena. filas: (iid, (valores de las columnas))."""
        tabla.delete(*tabla.get_children())
        for iid, valores in filas:
            tabla.insert("", tk.END, iid=iid, values=valores)

    def cargar_catalogos(self):
        """Las listas desplegables de áreas, puestos y prestaciones (texto -> id)."""
        self.areas = {a["nombre"]: a["id_area"] for a in datos.areas()}
        self.puestos = {f"{p['nombre']} ({p['area']})": p["id_puesto"] for p in datos.puestos()}
        self.lista_prestaciones = datos.prestaciones()

        self.cmb_area_emp.configure(values=[TODAS] + list(self.areas))
        self.cmb_puesto_emp.configure(values=[TODOS] + list(self.puestos))
        self.cmb_area_pue.configure(values=[TODAS] + list(self.areas))
        self.cmb_puesto.configure(values=list(self.puestos))
        self.cmb_puesto_area.configure(values=list(self.areas))
        self.lst_prestaciones.delete(0, tk.END)
        for p in self.lista_prestaciones:
            cuanto = f"${p['valor']}" if p["forma_calculo"] == "MONTO_FIJO" else f"{p['valor']} %"
            self.lst_prestaciones.insert(tk.END, f"{p['nombre']} ({cuanto})")

    # =========================================================================
    #  EMPLEADOS
    # =========================================================================

    def on_filtrar_empleados(self):
        filas = datos.buscar_empleados(
            texto=self.ent_buscar_emp.get().strip(),
            id_area=self.areas.get(self.cmb_area_emp.get()),        # "(todas)" no está en el diccionario: da None
            id_puesto=self.puestos.get(self.cmb_puesto_emp.get()),
            estatus=self.cmb_estatus_emp.get() or "TODOS")
        self.llenar_tabla(self.tree_empleados, [
            (f["id_empleado"], (f["numero_empleado"], f["nombre_completo"], f["area"] or "", f["puesto"] or "",
                                self.dinero(f["salario_diario"]), f["estatus"])) for f in filas])
        self.lbl_mensaje_emp.configure(text=f"{len(filas)} empleados")

    def on_quitar_filtros_empleados(self):
        self.ent_buscar_emp.delete(0, tk.END)
        self.cmb_area_emp.set(TODAS)
        self.cmb_puesto_emp.set(TODOS)
        self.cmb_estatus_emp.set("ACTIVO")
        self.on_filtrar_empleados()

    def on_elegir_empleado(self, event=None):
        """Al hacer clic en un renglón, sus datos pasan al formulario para cambiarlos."""
        seleccion = self.tree_empleados.selection()
        if not seleccion:
            return
        e = datos.empleado(int(seleccion[0]))
        self.id_empleado_elegido = e["id_empleado"]
        for columna in CAJAS_EMPLEADO:
            self.poner(getattr(self, "ent_" + columna), e[columna])
        nombre_puesto = next((t for t, i in self.puestos.items() if i == e["id_puesto"]), "")
        self.cmb_puesto.set(nombre_puesto)
        self.cmb_forma_pago.set(e["forma_pago"])
        self.sindicalizado.set(e["sindicalizado"])
        baja = f" · BAJA desde {e['fecha_baja']}" if e["estatus"] == "BAJA" else ""
        self.lbl_mensaje_emp.configure(text=f"Editando a {e['numero_empleado']}{baja}")

    def on_nuevo_empleado(self):
        """Deja el formulario en blanco: lo que se guarde será un empleado nuevo."""
        self.id_empleado_elegido = None
        for columna in CAJAS_EMPLEADO:
            self.poner(getattr(self, "ent_" + columna), None)
        self.poner(self.ent_entidad, "Puebla")
        self.poner(self.ent_fecha_ingreso, date.today())
        self.cmb_puesto.set("")
        self.cmb_forma_pago.set("TRANSFERENCIA")
        self.sindicalizado.set(False)
        self.tree_empleados.selection_remove(self.tree_empleados.selection())
        self.lbl_mensaje_emp.configure(text="Empleado nuevo")

    def on_guardar_empleado(self):
        """
        Junta el formulario en un diccionario (una llave por columna de la tabla empleado)
        y lo manda a datos.py. Aquí solo se revisa que lo obligatorio no esté vacío; el
        resto (RFC, CURP, CLABE, fechas...) lo revisan las reglas CHECK de la base, que
        valen también si alguien escribe directo en ella.
        """
        empleado = {
            "id_empleado": self.id_empleado_elegido,
            "numero_empleado": self.texto(self.ent_numero_empleado),
            "nombres": self.texto(self.ent_nombres),
            "primer_apellido": self.texto(self.ent_primer_apellido),
            "segundo_apellido": self.texto(self.ent_segundo_apellido),
            "fecha_nacimiento": self.texto(self.ent_fecha_nacimiento),
            "rfc": (self.texto(self.ent_rfc) or "").upper() or None,
            "curp": (self.texto(self.ent_curp) or "").upper() or None,
            "nss": self.texto(self.ent_nss),
            "correo": self.texto(self.ent_correo),
            "calle": self.texto(self.ent_calle),
            "numero_exterior": self.texto(self.ent_numero_exterior),
            "numero_interior": self.texto(self.ent_numero_interior),
            "colonia": self.texto(self.ent_colonia),
            "codigo_postal": self.texto(self.ent_codigo_postal),
            "municipio": self.texto(self.ent_municipio),
            "entidad": self.texto(self.ent_entidad),
            "fecha_ingreso": self.texto(self.ent_fecha_ingreso),
            "salario_diario": self.texto(self.ent_salario_diario),
            "sindicalizado": self.sindicalizado.get(),
            "forma_pago": self.cmb_forma_pago.get(),
            "clabe": self.texto(self.ent_clabe),
            "id_puesto": self.puestos.get(self.cmb_puesto.get()),
        }
        obligatorios = {"numero_empleado": "Número", "nombres": "Nombres", "primer_apellido": "Primer apellido",
                        "fecha_nacimiento": "Nacimiento", "rfc": "RFC", "curp": "CURP", "nss": "NSS",
                        "correo": "Correo", "calle": "Calle", "numero_exterior": "Número exterior",
                        "colonia": "Colonia", "codigo_postal": "Código postal", "municipio": "Municipio",
                        "entidad": "Entidad", "fecha_ingreso": "Ingreso", "salario_diario": "Salario diario",
                        "id_puesto": "Puesto"}
        faltan = [nombre for campo, nombre in obligatorios.items() if empleado[campo] is None]
        if faltan:
            messagebox.showwarning("Empleado", "Faltan datos: " + ", ".join(faltan))
            return
        try:
            if self.id_empleado_elegido is None:
                self.id_empleado_elegido = datos.alta_empleado(empleado)
                aviso = f"Alta de {empleado['numero_empleado']} guardada"
            else:
                datos.cambio_empleado(empleado)
                aviso = f"Cambios de {empleado['numero_empleado']} guardados"
        except psycopg.Error as error:
            messagebox.showerror("Empleado", datos.mensaje_de_error(error))
            return
        self.on_filtrar_empleados()
        self.on_filtrar_puestos()          # cambió cuántos ocupan cada puesto
        self.lbl_mensaje_emp.configure(text=aviso)

    def on_baja_empleado(self):
        if self.id_empleado_elegido is None:
            messagebox.showinfo("Baja", "Primero elija un empleado de la lista.")
            return
        numero = self.texto(self.ent_numero_empleado)
        if not messagebox.askyesno("Baja", f"¿Dar de baja a {numero} con fecha de hoy?\n"
                                   "No se borra: queda con estatus BAJA y su historial se conserva."):
            return
        try:
            datos.baja_empleado(self.id_empleado_elegido, numero, date.today())
        except psycopg.Error as error:
            messagebox.showerror("Baja", datos.mensaje_de_error(error))
            return
        self.on_filtrar_empleados()
        self.on_filtrar_puestos()
        self.lbl_mensaje_emp.configure(text=f"{numero} dado de baja")

    # =========================================================================
    #  PUESTOS
    # =========================================================================

    def on_filtrar_puestos(self):
        filas = datos.buscar_puestos(texto=self.ent_buscar_pue.get().strip(),
                                     id_area=self.areas.get(self.cmb_area_pue.get()))
        self.llenar_tabla(self.tree_puestos, [
            (f["id_puesto"], (f["nombre"], f["area"], self.dinero(f["salario_minimo"]),
                              self.dinero(f["salario_maximo"]), f["empleados"], f["prestaciones"])) for f in filas])
        self.lbl_mensaje_pue.configure(text=f"{len(filas)} puestos")

    def on_quitar_filtros_puestos(self):
        self.ent_buscar_pue.delete(0, tk.END)
        self.cmb_area_pue.set(TODAS)
        self.on_filtrar_puestos()

    def on_elegir_puesto(self, event=None):
        seleccion = self.tree_puestos.selection()
        if not seleccion:
            return
        p = datos.puesto(int(seleccion[0]))
        self.id_puesto_elegido = p["id_puesto"]
        self.poner(self.ent_puesto_nombre, p["nombre"])
        self.poner(self.ent_salario_minimo, p["salario_minimo"])
        self.poner(self.ent_salario_maximo, p["salario_maximo"])
        self.cmb_puesto_area.set(next(n for n, i in self.areas.items() if i == p["id_area"]))
        self.lst_prestaciones.selection_clear(0, tk.END)
        for posicion, prestacion in enumerate(self.lista_prestaciones):
            if prestacion["id_prestacion"] in p["prestaciones"]:
                self.lst_prestaciones.selection_set(posicion)
        self.lbl_mensaje_pue.configure(text=f"Editando el puesto {p['nombre']}")

    def on_nuevo_puesto(self):
        self.id_puesto_elegido = None
        for caja in (self.ent_puesto_nombre, self.ent_salario_minimo, self.ent_salario_maximo):
            self.poner(caja, None)
        self.cmb_puesto_area.set("")
        self.lst_prestaciones.selection_clear(0, tk.END)
        self.tree_puestos.selection_remove(self.tree_puestos.selection())
        self.lbl_mensaje_pue.configure(text="Puesto nuevo")

    def on_guardar_puesto(self):
        puesto = {
            "id_puesto": self.id_puesto_elegido,
            "nombre": self.texto(self.ent_puesto_nombre),
            "id_area": self.areas.get(self.cmb_puesto_area.get()),
            "salario_minimo": self.texto(self.ent_salario_minimo),
            "salario_maximo": self.texto(self.ent_salario_maximo),
        }
        if None in (puesto["nombre"], puesto["id_area"], puesto["salario_minimo"], puesto["salario_maximo"]):
            messagebox.showwarning("Puesto", "Faltan datos: nombre, área y los dos salarios son obligatorios.")
            return
        elegidas = [self.lista_prestaciones[i]["id_prestacion"] for i in self.lst_prestaciones.curselection()]
        try:
            self.id_puesto_elegido = datos.guardar_puesto(puesto, elegidas)
        except psycopg.Error as error:
            messagebox.showerror("Puesto", datos.mensaje_de_error(error))
            return
        self.cargar_catalogos()            # el puesto nuevo o renombrado aparece en las listas
        self.on_filtrar_puestos()
        self.lbl_mensaje_pue.configure(text=f"Puesto {puesto['nombre']} guardado")

    # =========================================================================
    #  NÓMINA
    # =========================================================================

    def cargar_semanas(self, elegir=None):
        """
        La lista de semanas: las que ya tienen nómina y, además, las 5 más recientes
        aunque todavía no se calculen. Cada una dice su estado.
        """
        estados = {p["fecha_inicio"]: p["estado"] for p in datos.periodos()}
        lunes_actual = date.today() - timedelta(days=date.today().weekday())
        todos_los_lunes = set(estados) | {lunes_actual - timedelta(weeks=n) for n in range(5)}
        self.semanas = {}
        for lunes in sorted(todos_los_lunes, reverse=True):
            anio, numero, _ = lunes.isocalendar()
            estado = {"CALCULADO": "calculada", "PAGADO": "PAGADA"}.get(estados.get(lunes), "sin calcular")
            texto = f"Semana {numero} de {anio} · {lunes:%d/%m} al {lunes + timedelta(days=6):%d/%m} · {estado}"
            self.semanas[texto] = lunes
        self.cmb_semana.configure(values=list(self.semanas))
        texto_elegido = next((t for t, l in self.semanas.items() if l == elegir), None)
        self.cmb_semana.set(texto_elegido or next(iter(self.semanas)))
        self.on_ver_semana()

    def semana_elegida(self):
        return self.semanas.get(self.cmb_semana.get())

    def on_ver_semana(self):
        lunes = self.semana_elegida()
        periodo = datos.periodo_de(lunes)
        self.txt_detalle.delete("1.0", tk.END)
        if periodo is None:
            self.llenar_tabla(self.tree_pagos, [])
            self.lbl_estado_semana.configure(text="Todavía no se calcula: use «Generar nómina».")
            self.lbl_totales.configure(text="")
            self.btn_pagar.state(["disabled"])
            self.btn_generar.state(["!disabled"])
            return
        pagos = datos.pagos_de(periodo["id_periodo"])
        self.llenar_tabla(self.tree_pagos, [
            (g["id_pago"], (g["numero_empleado"], g["nombre_completo"], g["puesto"] or "", g["dias_pagados"],
                            self.dinero(g["total_percepciones"]), self.dinero(g["total_deducciones"]),
                            self.dinero(g["neto"]))) for g in pagos])
        pagada = periodo["estado"] == "PAGADO"
        self.btn_pagar.state(["disabled"] if pagada else ["!disabled"])
        self.btn_generar.state(["disabled"] if pagada else ["!disabled"])
        self.lbl_estado_semana.configure(
            text="PAGADA: ya no se puede cambiar." if pagada else "Calculada: se puede recalcular o marcar como pagada.")
        percepciones = sum((g["total_percepciones"] for g in pagos), Decimal(0))
        deducciones = sum((g["total_deducciones"] for g in pagos), Decimal(0))
        neto = sum((g["neto"] for g in pagos), Decimal(0))
        self.lbl_totales.configure(
            text=f"{len(pagos)} pagos   ·   percepciones ${self.dinero(percepciones)}   ·   "
                 f"deducciones ${self.dinero(deducciones)}   ·   neto a pagar ${self.dinero(neto)}")

    def on_generar_nomina(self):
        lunes = self.semana_elegida()
        if datos.periodo_de(lunes) and not messagebox.askyesno(
                "Nómina", "Esa semana ya está calculada. ¿Volver a calcularla con las incidencias de hoy?"):
            return
        try:
            cuantos = datos.generar_nomina(lunes)
        except psycopg.Error as error:
            messagebox.showerror("Nómina", datos.mensaje_de_error(error))
            return
        except ValueError as error:
            messagebox.showerror("Nómina", str(error))
            return
        self.cargar_semanas(elegir=lunes)
        messagebox.showinfo("Nómina", f"Listo: {cuantos} pagos calculados.")

    def on_marcar_pagada(self):
        lunes = self.semana_elegida()
        periodo = datos.periodo_de(lunes)
        if not messagebox.askyesno("Nómina", f"¿Marcar la semana {periodo['numero']} como PAGADA?\n"
                                   "Después ya no se puede recalcular ni cambiar."):
            return
        datos.marcar_pagada(periodo["id_periodo"], periodo["numero"], periodo["anio"])
        self.cargar_semanas(elegir=lunes)

    def on_elegir_pago(self, event=None):
        """El detalle del pago: cada renglón con su importe y la cuenta que lo explica."""
        seleccion = self.tree_pagos.selection()
        if not seleccion:
            return
        self.txt_detalle.delete("1.0", tk.END)
        for r in datos.detalle_de(int(seleccion[0])):
            signo = "+" if r["tipo"] == "PERCEPCION" else "−"
            self.txt_detalle.insert(tk.END, f"{signo} {r['nombre']:<28} {self.dinero(r['importe']):>12}   "
                                            f"{r['explicacion']}\n")

    def on_recibo_pdf(self):
        """El recibo PDF del pago elegido en la tabla."""
        seleccion = self.tree_pagos.selection()
        if not seleccion:
            messagebox.showinfo("Recibo PDF", "Elija primero un pago de la tabla.")
            return
        id_pago = int(seleccion[0])
        encabezado = datos.encabezado_del_recibo(id_pago)
        nombre = f"recibo_{encabezado['numero_empleado']}_semana{encabezado['numero']}_{encabezado['anio']}.pdf"
        self.guardar_recibos(nombre, [id_pago])

    def on_recibos_semana_pdf(self):
        """Un solo PDF con los recibos de TODOS los empleados de la semana, una hoja cada uno."""
        periodo = datos.periodo_de(self.semana_elegida())
        if periodo is None:
            messagebox.showinfo("Recibos PDF", "Esa semana todavía no se calcula: use «Generar nómina».")
            return
        ids = [g["id_pago"] for g in datos.pagos_de(periodo["id_periodo"])]
        self.guardar_recibos(f"recibos_semana{periodo['numero']}_{periodo['anio']}.pdf", ids)

    def guardar_recibos(self, nombre_sugerido, ids_pago):
        """Pregunta dónde guardar, escribe el PDF y lo abre con el visor de Windows."""
        ruta = filedialog.asksaveasfilename(
            title="Guardar recibo PDF", defaultextension=".pdf", filetypes=[("PDF", "*.pdf")],
            initialfile=nombre_sugerido)
        if not ruta:
            return
        pagos = [(datos.encabezado_del_recibo(i), datos.detalle_de(i)) for i in ids_pago]
        try:
            recibo_pdf.escribir_recibos(ruta, pagos)
        except PermissionError:
            messagebox.showerror("Recibo PDF", "No se pudo escribir el archivo: ¿está abierto en otro programa?")
            return
        os.startfile(ruta)

    def on_respaldo(self):
        """Guarda TODA la información de la empresa como INSERTs en un .sql (ver datos.escribir_respaldo)."""
        ruta = filedialog.asksaveasfilename(
            title="Guardar respaldo", defaultextension=".sql", filetypes=[("Script SQL", "*.sql")],
            initialdir=datos.CARPETA_BD, initialfile=f"respaldo_{date.today():%Y%m%d}.sql")
        if not ruta:
            return
        datos.escribir_respaldo(ruta)
        messagebox.showinfo("Respaldo", f"Respaldo guardado en:\n{ruta}")


if __name__ == "__main__":
    app = Raya()
    app.run()
