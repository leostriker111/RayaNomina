"""
Toma capturas de cada pantalla de Raya con cada rol, para la guía de uso.

    python herramientas/capturar_pantallas.py [carpeta_salida]

Abre la aplicación de verdad, entra con los usuarios de demostración y va guardando PNG.
Necesita la base `raya` con la demostración (herramientas/crear_base.ps1 -Demo).
"""
import ctypes
import sys
from pathlib import Path

from PIL import ImageGrab

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
ctypes.windll.shcore.SetProcessDpiAwareness(1)

from pantallas.p_empleados import FormularioEmpleado, VentanaDescuentos  # noqa: E402
from pantallas.p_nomina import VentanaRecibo  # noqa: E402
from pantallas.ventana import Aplicacion  # noqa: E402
from raya import bd, consultas, seguridad  # noqa: E402

SALIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "escolar" / "capturas"
SALIDA.mkdir(parents=True, exist_ok=True)

# (archivo, correo, contraseña, pantalla del menú, acción extra)
RECORRIDO = [
    ("01_inicio_de_sesion", None, None, None, None),
    ("02_inicio_nominas", "nominas@teocintle.example", "Nominas2026x", "Inicio", None),
    ("03_empleados_rh", "rh@teocintle.example", "RecursosH2026", "Empleados", None),
    ("04_formulario_empleado", "rh@teocintle.example", "RecursosH2026", "Empleados", "formulario"),
    ("05_descuentos", "rh@teocintle.example", "RecursosH2026", "Empleados", "descuentos"),
    ("06_incidencias_supervisor", "supervisor@teocintle.example", "Supervisor2026", "Incidencias", None),
    ("07_incidencias_rh", "rh@teocintle.example", "RecursosH2026", "Incidencias", None),
    ("08_nomina_semanas", "nominas@teocintle.example", "Nominas2026x", "Nómina semanal", None),
    ("09_detalle_recibo", "nominas@teocintle.example", "Nominas2026x", "Nómina semanal", "recibo"),
    ("10_inicio_direccion", "direccion@teocintle.example", "Direccion2026", "Inicio", None),
    ("11_consultas", "direccion@teocintle.example", "Direccion2026", "Consultas", "consulta"),
]


def foto(ventana, nombre):
    ventana.update()
    x, y = ventana.winfo_rootx(), ventana.winfo_rooty()
    ImageGrab.grab(bbox=(x, y, x + ventana.winfo_width(), y + ventana.winfo_height()), all_screens=True).save(SALIDA / f"{nombre}.png")
    print("  ", nombre)


def abrir_extra(app, actual, extra):
    """Abre la ventana secundaria que se quiere fotografiar; regresa la ventana a capturar."""
    if extra == "formulario":
        fila = next(f for f in actual.filas if f["numero_empleado"] == "E0005")
        return FormularioEmpleado(actual, bd.consultar_uno(consultas.EMPLEADO_POR_ID, {"id_empleado": fila["id_empleado"]}))
    if extra == "descuentos":
        return VentanaDescuentos(actual, next(f for f in actual.filas if f["numero_empleado"] == "E0013"))
    if extra == "recibo":
        actual.arbol_semanas.selection_set("1")
        actual.update()
        return VentanaRecibo(actual, next(r for r in actual.recibos if r["numero_empleado"] == "E0009")["id_recibo"])
    if extra == "consulta":
        actual.menu.set("Costo de cada semana")
        actual.mostrar()
        actual.ejecutar()
    return app


def main():
    app = Aplicacion()
    app.geometry("1240x760+40+40")
    app.attributes("-topmost", True)
    pasos = list(RECORRIDO)

    def siguiente():
        if not pasos:
            app.destroy()
            return
        nombre, correo, clave, pantalla, extra = pasos.pop(0)
        if correo is None:
            app.mostrar_inicio_de_sesion()
            app.after(700, lambda: (foto(app, nombre), app.after(200, siguiente)))
            return
        app.sesion = seguridad.entrar(correo, clave)
        app.mostrar_marco()
        app.ir_a(pantalla)
        actual = app.contenido.winfo_children()[0]

        def despues():
            ventana = abrir_extra(app, actual, extra)
            if ventana is not app:
                ventana.attributes("-topmost", True)

            def tomar():
                foto(ventana, nombre)
                if ventana is not app:
                    ventana.destroy()
                app.after(300, siguiente)
            app.after(900, tomar)
        app.after(900, despues)

    app.after(500, siguiente)
    app.mainloop()


if __name__ == "__main__":
    main()
