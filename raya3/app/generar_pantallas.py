"""
Vuelve a generar rayaui.py a partir de raya.ui, sin abrir el diseñador.

    python raya3/app/generar_pantallas.py

Las pantallas se DIBUJAN en Pygubu Designer (pip install pygubu-designer; se abre con
`pygubu-designer raya3/app/raya.ui`). Al guardar, el diseñador escribe rayaui.py solo
(el proyecto tiene activado "generar código al guardar"). Este script hace lo mismo que
ese botón, para cuando se cambia raya.ui sin el diseñador abierto.

Qué genera Pygubu con la plantilla "codescript":
    rayaui.py  -> la clase RayaUI con TODOS los widgets en código tkinter normal.
                  Se REESCRIBE cada vez: no hay que tocarlo a mano.
    raya.py    -> la clase Raya(RayaUI), donde va lo que hace cada botón.
                  Solo se crea si no existe: nuestro código nunca se pierde.
"""
import tkinter as tk
from pathlib import Path

from pygubudesigner.codegen import ScriptGenerator
from pygubudesigner.main import init_plugin_widgets
from pygubudesigner.services.project import Project

UI = Path(__file__).resolve().parent / "raya.ui"


class _Dato:
    def __init__(self, clase):
        self.classname = clase


class _ArbolDelDiseñador:
    """Lo único que el generador le pide al árbol de widgets del diseñador."""

    def __init__(self, proyecto):
        self.uidef = proyecto.uidefinition

    def tree_to_uidef(self):
        return self.uidef

    def find_item_byid(self, identificador):
        for widget in self.uidef.widgets():
            if widget.identifier == identificador:
                return None, _Dato(widget.classname)
        raise KeyError(identificador)


class _DiseñadorSinVentana:
    def __init__(self, proyecto):
        self.current_project = proyecto
        self.tree_editor = _ArbolDelDiseñador(proyecto)
        self.translator = lambda texto: texto


if __name__ == "__main__":
    raiz = tk.Tk()          # el generador usa funciones de tkinter que piden una ventana raíz
    raiz.withdraw()
    init_plugin_widgets()
    proyecto = Project.load(UI)
    ScriptGenerator(_DiseñadorSinVentana(proyecto)).generate_code()
    raiz.destroy()
    print("Listo: rayaui.py generado desde", UI.name)
