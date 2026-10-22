"""
Colores, letras y piezas de pantalla que se repiten (la "identidad" de Raya en la app).

Inspiración: SAP Fiori (Horizon). De ahí se toman cuatro ideas, no el código:
  1. menú lateral fijo con las aplicaciones a las que el rol tiene acceso;
  2. cada pantalla con encabezado (título + descripción) y barra de herramientas;
  3. listas en tablas limpias, con filtro arriba y acciones a la derecha;
  4. el ESTADO de cada cosa con un color que siempre significa lo mismo.
"""
import tkinter
from datetime import date
from decimal import Decimal
from tkinter import ttk

import customtkinter as ctk

from raya import ajustes

AZUL = "#1E3A5F"          # color principal de Raya
AZUL_CLARO = "#2C5282"
VERDE = "#38A169"         # pagado, aprobado, correcto
AMBAR = "#B7791F"         # en revisión, pendiente
ROJO = "#C53030"          # error, rechazado, baja
GRIS = "#6B7280"
FONDO = "#F5F6F7"
TARJETA = "#FFFFFF"
LINEA = "#E5E7EB"
TEXTO = "#1F2937"

LETRA = "Segoe UI"

COLOR_DE_ESTADO = {
    "ABIERTO": GRIS, "CALCULADO": AZUL_CLARO, "EN_AUTORIZACION": AMBAR, "RECHAZADO": ROJO,
    "AUTORIZADO": VERDE, "PAGADO": VERDE, "TIMBRADO": AZUL, "CERRADO": GRIS,
    "CAPTURADA": AMBAR, "RECHAZADA": ROJO, "BAJA": ROJO, "BLOQUEADO": ROJO,
    # ACTIVO y APROBADA van sin color: son lo normal, y si todo se pinta nada resalta
}


def poner_icono(ventana):
    """
    El ícono de Raya en la barra de título. En un CTkToplevel hay que ponerlo un poco
    DESPUÉS de crearlo: CustomTkinter pone el suyo a los 200 ms y taparía el nuestro.
    """
    if not ajustes.ICONO.exists():
        return
    ventana.iconbitmap(str(ajustes.ICONO))
    if isinstance(ventana, ctk.CTkToplevel):
        ventana.after(250, lambda: ventana.iconbitmap(str(ajustes.ICONO)))


def preparar_tablas():
    """El estilo de ttk.Treeview (CustomTkinter no trae tabla propia)."""
    estilo = ttk.Style()
    estilo.theme_use("clam")
    estilo.configure("Treeview", rowheight=28, font=(LETRA, 10), background=TARJETA, fieldbackground=TARJETA,
                     foreground=TEXTO, borderwidth=0)
    estilo.configure("Treeview.Heading", font=(LETRA, 10, "bold"), background="#EEF1F4", foreground=TEXTO,
                     relief="flat", padding=(6, 6))
    estilo.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", TEXTO)])


def encabezado(contenedor, titulo, descripcion):
    marco = ctk.CTkFrame(contenedor, fg_color="transparent")
    marco.pack(fill="x", padx=24, pady=(18, 4))
    ctk.CTkLabel(marco, text=titulo, font=(LETRA, 22, "bold"), text_color=TEXTO).pack(anchor="w")
    ctk.CTkLabel(marco, text=descripcion, font=(LETRA, 12), text_color=GRIS).pack(anchor="w")
    return marco


def barra(contenedor):
    """Barra de herramientas: a la izquierda filtros, a la derecha acciones."""
    marco = ctk.CTkFrame(contenedor, fg_color="transparent")
    marco.pack(fill="x", padx=24, pady=(8, 6))
    return marco


def boton(contenedor, texto, comando, principal=True, peligro=False, ancho=130):
    if peligro:
        return ctk.CTkButton(contenedor, text=texto, command=comando, width=ancho, corner_radius=4,
                             fg_color="transparent", border_width=1, border_color=ROJO, text_color=ROJO,
                             hover_color="#FDECEC", font=(LETRA, 12))
    if principal:
        return ctk.CTkButton(contenedor, text=texto, command=comando, width=ancho, corner_radius=4,
                             fg_color=AZUL, hover_color=AZUL_CLARO, font=(LETRA, 12, "bold"))
    return ctk.CTkButton(contenedor, text=texto, command=comando, width=ancho, corner_radius=4,
                         fg_color="transparent", border_width=1, border_color=AZUL, text_color=AZUL,
                         hover_color="#E8EEF6", font=(LETRA, 12))


def tarjeta(contenedor, **opciones):
    return ctk.CTkFrame(contenedor, fg_color=TARJETA, corner_radius=4, border_width=1, border_color=LINEA, **opciones)


def tabla(contenedor, columnas, alto=14):
    """
    columnas: lista de (clave, título, ancho, alineación). Regresa el Treeview.
    Los renglones nones se pintan de otro tono para no perder la vista al recorrer.
    """
    marco = tkinter.Frame(contenedor, background=TARJETA)
    marco.pack(fill="both", expand=True, padx=1, pady=1)
    vista = ttk.Treeview(marco, columns=[c[0] for c in columnas], show="headings", height=alto, selectmode="browse")
    for clave, titulo, ancho, alineacion in columnas:
        vista.heading(clave, text=titulo, anchor=alineacion)
        vista.column(clave, width=ancho, anchor=alineacion, stretch=clave == columnas[1][0])
    barra_v = ttk.Scrollbar(marco, orient="vertical", command=vista.yview)
    vista.configure(yscrollcommand=barra_v.set)
    vista.pack(side="left", fill="both", expand=True)
    barra_v.pack(side="right", fill="y")
    vista.tag_configure("non", background="#FAFBFC")
    for estado, color in COLOR_DE_ESTADO.items():
        vista.tag_configure(estado, foreground=color)
    return vista


def llenar(vista, filas, columna_estado=None):
    """Vacía la tabla y la vuelve a llenar; el id de cada renglón es la primera columna de la fila."""
    vista.delete(*vista.get_children())
    for numero, fila in enumerate(filas):
        etiquetas = ["non"] if numero % 2 else []
        if columna_estado is not None:
            etiquetas.append(str(fila[columna_estado]))
        vista.insert("", "end", iid=str(fila[0]), values=[_texto(v) for v in fila[1:]], tags=etiquetas)


def _texto(valor):
    if valor is None:
        return ""
    if isinstance(valor, Decimal):
        return f"{valor:,.2f}"
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    return str(valor)


def seleccionado(vista):
    """El id del renglón elegido, o None."""
    eleccion = vista.selection()
    return int(eleccion[0]) if eleccion else None
