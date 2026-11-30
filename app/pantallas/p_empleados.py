"""
Empleados: buscar, dar de alta, cambiar, dar de baja, descuentos fijos y acceso al sistema.
Solo RH puede cambiar; Dirección y Nóminas solo consultan.
"""
from datetime import date
from decimal import Decimal, InvalidOperation

import customtkinter as ctk

from pantallas import estilo
from raya import bd, consultas, empleados, seguridad

COLUMNAS = [("numero_empleado", "Número", 80, "izq"), ("nombre_completo", "Nombre", 240, "izq"),
            ("area", "Área", 130, "izq"), ("puesto", "Puesto", 150, "izq"),
            ("salario_diario", "Salario diario", 110, "der"), ("forma_pago", "Pago", 120, "izq"),
            ("estatus", "Estatus", 80, "izq")]


class PantallaEmpleados(ctk.CTkFrame):
    def __init__(self, padre, sesion, app):
        super().__init__(padre, fg_color="transparent")
        self.sesion = sesion
        self.puede_editar = sesion.puede("editar_empleados")
        estilo.titulo(self, "Empleados", "La plantilla de la panadería. Nadie se borra: se da de baja.").pack(anchor="w")

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", pady=(18, 10))
        self.buscar = ctk.CTkEntry(barra, placeholder_text="Buscar por nombre, número o RFC", width=300, height=34,
                                   border_color=estilo.COSTURA, fg_color=estilo.HOJA, font=estilo.letra(13))
        self.buscar.pack(side="left")
        self.buscar.bind("<KeyRelease>", lambda _e: self.cargar())
        self.solo_activos = ctk.CTkCheckBox(barra, text="Solo activos", command=self.cargar, font=estilo.letra(13),
                                            fg_color=estilo.LADRILLO, hover_color=estilo.LADRILLO_OSCURO, text_color=estilo.TINTA)
        self.solo_activos.select()
        self.solo_activos.pack(side="left", padx=16)
        if self.puede_editar:
            estilo.boton_principal(barra, "Nuevo empleado", lambda: FormularioEmpleado(self, None)).pack(side="right")
            # Lo que se hace con el empleado elegido en la tabla, en su propia fila
            acciones = ctk.CTkFrame(self, fg_color="transparent")
            acciones.pack(fill="x", pady=(0, 10))
            ctk.CTkLabel(acciones, text="Con el elegido:", font=estilo.letra(12), text_color=estilo.TINTA_SUAVE).pack(side="left", padx=(0, 10))
            for texto, comando in (("Editar", self.editar), ("Dar de baja", self.dar_de_baja),
                                   ("Descuentos", self.descuentos), ("Dar acceso al sistema", self.dar_acceso)):
                estilo.boton_secundario(acciones, texto, comando, width=110).pack(side="left", padx=(0, 8))

        marco, self.arbol = estilo.tabla(self, COLUMNAS, alto=16)
        marco.pack(fill="both", expand=True)
        if self.puede_editar:
            self.arbol.bind("<Double-1>", lambda _e: self.editar())
        self.cargar()

    def cargar(self):
        self.filas = bd.consultar(consultas.LISTAR_EMPLEADOS, {"texto": self.buscar.get().strip(),
                                                                "solo_activos": bool(self.solo_activos.get())})
        estilo.llenar(self.arbol, self.filas, COLUMNAS, estado_de="estatus")

    def elegido(self):
        fila = estilo.seleccionado(self.arbol, self.filas)
        if fila is None:
            estilo.avisar("Elija un empleado", "Primero seleccione un renglón de la tabla.")
        return fila

    def editar(self):
        fila = self.elegido()
        if fila:
            FormularioEmpleado(self, bd.consultar_uno(consultas.EMPLEADO_POR_ID, {"id_empleado": fila["id_empleado"]}))

    def dar_de_baja(self):
        fila = self.elegido()
        if not fila or fila["estatus"] == "BAJA":
            return
        if estilo.confirmar(f"¿Dar de baja a {fila['nombre_completo']} con fecha de hoy?\n"
                            "Ya no entrará en los cálculos; sus recibos se conservan."):
            empleados.dar_de_baja(fila["id_empleado"], date.today(), self.sesion.id_usuario)
            self.cargar()

    def dar_acceso(self):
        fila = self.elegido()
        if not fila:
            return
        if bd.consultar_uno(consultas.USUARIO_DE_EMPLEADO, {"id_empleado": fila["id_empleado"]}):
            estilo.avisar("Ya tiene acceso", f"{fila['nombre_completo']} ya tiene usuario.")
            return
        empleado = bd.consultar_uno(consultas.EMPLEADO_POR_ID, {"id_empleado": fila["id_empleado"]})
        try:
            temporal = seguridad.crear_acceso_de_empleado(empleado, self.sesion.id_usuario)
        except Exception as e:
            estilo.error(bd.mensaje_de_error(e))
            return
        estilo.avisar("Acceso creado", f"Usuario: {empleado['correo']}\nContraseña temporal: {temporal}\n\n"
                                       "Désela en persona; no se volverá a mostrar.")

    def descuentos(self):
        fila = self.elegido()
        if fila:
            VentanaDescuentos(self, fila)


class FormularioEmpleado(ctk.CTkToplevel):
    """Alta (empleado = None) o cambio de un empleado."""

    def __init__(self, pantalla, empleado):
        super().__init__(pantalla)
        self.pantalla = pantalla
        self.empleado = empleado
        self.title("Nuevo empleado" if empleado is None else f"Editar {empleado['numero_empleado']}")
        self.configure(fg_color=estilo.HOJA)
        self.geometry("640x620")
        self.transient(pantalla.winfo_toplevel())
        self.after(100, self.grab_set)

        self.areas = bd.consultar(consultas.LISTAR_AREAS)
        self.puestos = bd.consultar(consultas.LISTAR_PUESTOS)
        self.jefes = [{"id_empleado": None, "etiqueta": "Sin jefe"}] + bd.consultar(consultas.POSIBLES_JEFES)
        e = empleado or {}

        cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, padx=28, pady=22)
        cuerpo.columnconfigure((0, 1), weight=1)
        self.campos = {}
        textos = [("nombre", "Nombre"), ("apellidos", "Apellidos"), ("rfc", "RFC"), ("curp", "CURP"),
                  ("nss", "NSS"), ("correo", "Correo"), ("fecha_ingreso", "Ingreso (AAAA-MM-DD)"),
                  ("salario_diario", "Salario diario")]
        for i, (clave, etiqueta) in enumerate(textos):
            self.campo_de_texto(cuerpo, clave, etiqueta, e.get(clave, date.today() if clave == "fecha_ingreso" else ""), i // 2, i % 2)

        self.area = self.lista(cuerpo, "Área", [a["nombre"] for a in self.areas], 4, 0,
                               next((a["nombre"] for a in self.areas if a["id_area"] == e.get("id_area")), None))
        self.puesto = self.lista(cuerpo, "Puesto", [p["nombre"] for p in self.puestos], 4, 1,
                                 next((p["nombre"] for p in self.puestos if p["id_puesto"] == e.get("id_puesto")), None))
        self.jefe = self.lista(cuerpo, "Jefe directo", [j["etiqueta"] for j in self.jefes if j["id_empleado"] != e.get("id_empleado")], 5, 0,
                               next((j["etiqueta"] for j in self.jefes if j["id_empleado"] == e.get("id_jefe")), "Sin jefe"))
        self.forma = self.lista(cuerpo, "Forma de pago", ["TRANSFERENCIA", "EFECTIVO"], 5, 1, e.get("forma_pago", "TRANSFERENCIA"))
        self.campo_de_texto(cuerpo, "clabe", "CLABE (18 dígitos)", e.get("clabe") or "", 6, 0)
        self.sindicalizado = ctk.CTkCheckBox(cuerpo, text="Sindicalizado (se le descuenta 1 % de cuota)", font=estilo.letra(13),
                                             fg_color=estilo.LADRILLO, hover_color=estilo.LADRILLO_OSCURO, text_color=estilo.TINTA)
        if e.get("sindicalizado"):
            self.sindicalizado.select()
        self.sindicalizado.grid(row=13, column=1, sticky="w", padx=6, pady=(18, 0))

        self.mensaje = ctk.CTkLabel(self, text="", text_color=estilo.ROJO, font=estilo.letra(12), wraplength=580, justify="left")
        self.mensaje.pack(fill="x", padx=28)
        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(fill="x", padx=28, pady=(6, 22))
        estilo.boton_principal(botones, "Guardar", self.guardar).pack(side="right")
        estilo.boton_secundario(botones, "Cancelar", self.destroy).pack(side="right", padx=(0, 8))

    def campo_de_texto(self, padre, clave, etiqueta, valor, fila, columna):
        ctk.CTkLabel(padre, text=etiqueta, font=estilo.letra(12, "bold"), text_color=estilo.TINTA).grid(
            row=fila * 2, column=columna, sticky="w", padx=6, pady=(10, 2))
        campo = ctk.CTkEntry(padre, height=34, border_color=estilo.COSTURA, fg_color="#FFFFFF", font=estilo.letra(13))
        campo.insert(0, str(valor))
        campo.grid(row=fila * 2 + 1, column=columna, sticky="ew", padx=6)
        self.campos[clave] = campo

    def lista(self, padre, etiqueta, opciones, fila, columna, actual):
        ctk.CTkLabel(padre, text=etiqueta, font=estilo.letra(12, "bold"), text_color=estilo.TINTA).grid(
            row=fila * 2, column=columna, sticky="w", padx=6, pady=(10, 2))
        menu = ctk.CTkOptionMenu(padre, values=opciones, height=34, fg_color="#FFFFFF", button_color=estilo.COSTURA,
                                 button_hover_color=estilo.TINTA_SUAVE, text_color=estilo.TINTA, font=estilo.letra(13),
                                 dropdown_font=estilo.letra(13))
        menu.set(actual or opciones[0])
        menu.grid(row=fila * 2 + 1, column=columna, sticky="ew", padx=6)
        return menu

    def guardar(self):
        texto = {clave: campo.get().strip() for clave, campo in self.campos.items()}
        try:
            ingreso = date.fromisoformat(texto["fecha_ingreso"])
        except ValueError:
            ingreso = None
        try:
            salario = Decimal(texto["salario_diario"].replace(",", ""))
        except InvalidOperation:
            salario = texto["salario_diario"]
        datos = {
            "id_empleado": self.empleado["id_empleado"] if self.empleado else None,
            "nombre": texto["nombre"], "apellidos": texto["apellidos"], "rfc": texto["rfc"].upper(),
            "curp": texto["curp"].upper(), "nss": texto["nss"], "correo": texto["correo"].lower(),
            "fecha_ingreso": ingreso, "salario_diario": salario, "forma_pago": self.forma.get(),
            "clabe": texto["clabe"] or None, "sindicalizado": bool(self.sindicalizado.get()),
            "id_area": next(a["id_area"] for a in self.areas if a["nombre"] == self.area.get()),
            "id_puesto": next(p["id_puesto"] for p in self.puestos if p["nombre"] == self.puesto.get()),
            "id_jefe": next(j["id_empleado"] for j in self.jefes if j["etiqueta"] == self.jefe.get()),
        }
        problemas, avisos = empleados.revisar(datos)
        if problemas:
            self.mensaje.configure(text="\n".join(problemas))
            return
        if avisos and not estilo.confirmar("\n".join(avisos) + "\n\n¿Guardar de todos modos?"):
            return
        try:
            empleados.guardar(datos, self.pantalla.sesion.id_usuario)
        except Exception as e:
            self.mensaje.configure(text=bd.mensaje_de_error(e))
            return
        self.pantalla.cargar()
        self.destroy()


class VentanaDescuentos(ctk.CTkToplevel):
    """Descuentos fijos de un empleado: INFONAVIT, FONACOT o préstamo."""
    COLUMNAS = [("tipo", "Tipo", 110, "izq"), ("monto_semanal", "Por semana", 100, "der"),
                ("monto_total", "Total", 100, "der"), ("cobrado", "Cobrado", 100, "der"),
                ("saldo", "Saldo", 100, "der"), ("activo", "Activo", 70, "izq")]

    def __init__(self, pantalla, empleado):
        super().__init__(pantalla)
        self.pantalla, self.empleado = pantalla, empleado
        self.title(f"Descuentos de {empleado['nombre_completo']}")
        self.configure(fg_color=estilo.HOJA)
        self.geometry("680x460")
        self.transient(pantalla.winfo_toplevel())
        self.after(100, self.grab_set)
        ctk.CTkLabel(self, text="El saldo no se teclea: se calcula con lo cobrado en semanas pagadas.",
                     font=estilo.letra(12), text_color=estilo.TINTA_SUAVE).pack(anchor="w", padx=24, pady=(18, 8))
        marco, self.arbol = estilo.tabla(self, self.COLUMNAS, alto=7)
        marco.pack(fill="both", expand=True, padx=24)

        alta = ctk.CTkFrame(self, fg_color="transparent")
        alta.pack(fill="x", padx=24, pady=16)
        self.tipo = ctk.CTkOptionMenu(alta, values=["INFONAVIT", "FONACOT", "PRESTAMO"], width=130, fg_color="#FFFFFF",
                                      button_color=estilo.COSTURA, text_color=estilo.TINTA)
        self.tipo.pack(side="left")
        self.semanal = ctk.CTkEntry(alta, placeholder_text="Por semana", width=110, border_color=estilo.COSTURA, fg_color="#FFFFFF")
        self.semanal.pack(side="left", padx=6)
        self.total = ctk.CTkEntry(alta, placeholder_text="Total (vacío = sin fin)", width=170, border_color=estilo.COSTURA, fg_color="#FFFFFF")
        self.total.pack(side="left")
        estilo.boton_principal(alta, "Agregar", self.agregar, width=90).pack(side="right")
        estilo.boton_secundario(alta, "Cancelar el elegido", self.cancelar).pack(side="right", padx=6)
        self.cargar()

    def cargar(self):
        self.filas = bd.consultar(consultas.DESCUENTOS_DE_EMPLEADO, {"id_empleado": self.empleado["id_empleado"]})
        estilo.llenar(self.arbol, self.filas, self.COLUMNAS)

    def agregar(self):
        try:
            semanal = Decimal(self.semanal.get().replace(",", ""))
            total = Decimal(self.total.get().replace(",", "")) if self.total.get().strip() else None
            empleados.agregar_descuento(self.empleado["id_empleado"], self.tipo.get(), semanal, total,
                                        self.pantalla.sesion.id_usuario)
        except InvalidOperation:
            estilo.error("Escriba los montos como números, por ejemplo 250.00")
            return
        except Exception as e:
            estilo.error(bd.mensaje_de_error(e))
            return
        self.semanal.delete(0, "end")
        self.total.delete(0, "end")
        self.cargar()

    def cancelar(self):
        fila = estilo.seleccionado(self.arbol, self.filas)
        if fila and fila["activo"] and estilo.confirmar(f"¿Dejar de cobrar este {fila['tipo']}?"):
            empleados.cancelar_descuento(fila["id_descuento"], self.pantalla.sesion.id_usuario)
            self.cargar()
