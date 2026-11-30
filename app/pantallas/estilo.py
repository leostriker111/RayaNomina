"""
Colores, letras y piezas que se repiten en todas las pantallas.

Identidad: "libro de raya". Papel cálido, tinta oscura y UN solo color de acento (ladrillo
de horno) para la acción principal de cada pantalla y lo seleccionado. El color de estado
(verde, ámbar, rojo) solo marca estados; lo normal va sin color. Ver DESIGN.md.
"""
import tkinter
from datetime import date, datetime
from decimal import Decimal
from tkinter import messagebox, ttk

import customtkinter as ctk

PAPEL = "#F5F1EA"            # fondo de trabajo
HOJA = "#FFFDF9"             # tablas y formularios
COSTURA = "#E3DCD0"          # líneas de 1 px
LOMO = "#2A2320"             # barra lateral
LOMO_TEXTO = "#E9E1D6"
LOMO_ACTIVO = "#3D332E"
TINTA = "#231F1C"
TINTA_SUAVE = "#6A6058"
LADRILLO = "#9A3B26"         # acción principal y selección
LADRILLO_OSCURO = "#7C2E1D"
SELECCION = "#F1DDD5"        # renglón seleccionado en una tabla
VERDE, AMBAR, ROJO, AZUL = "#2F6B3F", "#8A5D0B", "#A12A2A", "#2E4A6B"

COLOR_DE_ESTADO = {
    "ABIERTO": AZUL, "CALCULADO": AMBAR, "AUTORIZADO": VERDE, "PAGADO": TINTA_SUAVE,
    "CAPTURADA": AMBAR, "RECHAZADA": ROJO, "BAJA": ROJO,
}
NOMBRE_DE_ESTADO = {"ABIERTO": "Abierta", "CALCULADO": "Calculada", "AUTORIZADO": "Autorizada",
                    "PAGADO": "Pagada", "CAPTURADA": "Por revisar", "APROBADA": "Aprobada",
                    "RECHAZADA": "Rechazada", "ACTIVO": "Activo", "BAJA": "Baja",
                    "TRANSFERENCIA": "Transferencia", "EFECTIVO": "Efectivo", "PRESTAMO": "Préstamo"}

LETRA = "Segoe UI"


def letra(tamano=13, peso="normal"):
    return ctk.CTkFont(family=LETRA, size=tamano, weight=peso)


def preparar_tema():
    """Se llama una vez al arrancar: modo claro y estilo de las tablas (ttk.Treeview)."""
    ctk.set_appearance_mode("light")
    estilo = ttk.Style()
    estilo.theme_use("clam")
    estilo.configure("Treeview", background=HOJA, fieldbackground=HOJA, foreground=TINTA,
                     rowheight=30, borderwidth=0, font=(LETRA, 10))
    estilo.configure("Treeview.Heading", background=PAPEL, foreground=TINTA_SUAVE, relief="flat",
                     font=(LETRA, 9, "bold"), padding=(8, 6))
    estilo.map("Treeview", background=[("selected", SELECCION)], foreground=[("selected", TINTA)])
    estilo.map("Treeview.Heading", background=[("active", COSTURA)])
    estilo.configure("Vertical.TScrollbar", background=PAPEL, troughcolor=HOJA, bordercolor=HOJA,
                     arrowcolor=TINTA_SUAVE, relief="flat")


def boton_principal(padre, texto, comando, **extra):
    return ctk.CTkButton(padre, text=texto, command=comando, fg_color=LADRILLO, hover_color=LADRILLO_OSCURO,
                         text_color="#FFFFFF", corner_radius=6, height=34, font=letra(13, "bold"), **extra)


def boton_secundario(padre, texto, comando, **extra):
    return ctk.CTkButton(padre, text=texto, command=comando, fg_color="transparent", hover_color=COSTURA,
                         text_color=TINTA, border_color=COSTURA, border_width=1, corner_radius=6, height=34,
                         font=letra(13), **extra)


def titulo(padre, texto, subtitulo=""):
    """Encabezado de pantalla: título y una línea que dice para qué sirve."""
    marco = ctk.CTkFrame(padre, fg_color="transparent")
    ctk.CTkLabel(marco, text=texto, font=letra(22, "bold"), text_color=TINTA).pack(anchor="w")
    if subtitulo:
        ctk.CTkLabel(marco, text=subtitulo, font=letra(13), text_color=TINTA_SUAVE).pack(anchor="w", pady=(2, 0))
    return marco


def tabla(padre, columnas, alto=12):
    """
    Una tabla. columnas = [(clave, encabezado, ancho, "izq"|"der"), ...]
    Las cifras van a la derecha para que se lean las columnas de dinero.
    """
    marco = tkinter.Frame(padre, background=COSTURA, padx=1, pady=1)
    arbol = ttk.Treeview(marco, columns=[c[0] for c in columnas], show="headings", height=alto)
    for clave, encabezado, ancho, lado in columnas:
        ancla = "e" if lado == "der" else "w"
        arbol.heading(clave, text=encabezado, anchor=ancla)
        arbol.column(clave, width=ancho, anchor=ancla, stretch=lado != "der")
    barra = ttk.Scrollbar(marco, orient="vertical", command=arbol.yview)
    arbol.configure(yscrollcommand=barra.set)
    arbol.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")
    for estado, color in COLOR_DE_ESTADO.items():
        arbol.tag_configure(estado, foreground=color)
    arbol.tag_configure("par", background="#FBF8F3")
    return marco, arbol


def llenar(arbol, filas, columnas, estado_de=None):
    """Borra la tabla y la llena. El id de cada renglón es el índice en 'filas'."""
    arbol.delete(*arbol.get_children())
    for i, fila in enumerate(filas):
        valores = [formato(fila.get(c[0])) for c in columnas]
        etiquetas = ["par"] if i % 2 else []
        if estado_de and fila.get(estado_de) in COLOR_DE_ESTADO:
            etiquetas.append(fila[estado_de])
        arbol.insert("", "end", iid=str(i), values=valores, tags=etiquetas)


def formato(valor):
    if valor is None:
        return ""
    if isinstance(valor, bool):
        return "Sí" if valor else "No"
    if isinstance(valor, Decimal):
        return f"{valor:,.2f}"
    if isinstance(valor, datetime):
        return f"{valor:%d/%m/%Y %H:%M}"
    if isinstance(valor, date):
        return f"{valor:%d/%m/%Y}"
    if isinstance(valor, str) and valor in NOMBRE_DE_ESTADO:
        return NOMBRE_DE_ESTADO[valor]
    return str(valor)


def seleccionado(arbol, filas):
    """La fila elegida en la tabla, o None."""
    elegido = arbol.selection()
    return filas[int(elegido[0])] if elegido else None


def avisar(titulo_, texto):
    messagebox.showinfo(titulo_, texto)


def error(texto):
    messagebox.showerror("No se pudo", texto)


def confirmar(texto):
    return messagebox.askyesno("Confirmar", texto)


def pedir_texto(titulo_, pregunta):
    dialogo = ctk.CTkInputDialog(title=titulo_, text=pregunta, button_fg_color=LADRILLO,
                                 button_hover_color=LADRILLO_OSCURO)
    respuesta = dialogo.get_input()
    return respuesta.strip() if respuesta else None
