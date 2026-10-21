"""
Toma capturas de las pantallas de Raya para el manual (profesional/capturas/).

    python herramientas/capturar_pantallas.py

Abre la app de verdad, entra con distintos usuarios de prueba y fotografía cada
pantalla con PrintWindow (Workbench/herramientas/capturar_ventana.py), que
funciona aunque la ventana esté tapada o la sesión sea remota.
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "app"))
sys.path.insert(0, str(RAIZ.parents[2] / "Workbench" / "herramientas"))

from capturar_ventana import capturar                         # noqa: E402
from ventanas import principal                                  # noqa: E402

DESTINO = RAIZ / "profesional" / "capturas"
DESTINO.mkdir(parents=True, exist_ok=True)

app = principal.Aplicacion()
app.geometry("1280x720+0+0")      # arriba a la izquierda: lejos de la barra de tareas (PrintWindow no la pinta)
pasos = []


def foto(nombre):
    app.update()
    capturar(app.winfo_id(), DESTINO / f"{nombre}.png")


def entrar(correo, contrasena):
    app.mostrar_inicio_de_sesion()
    app.campo_correo.insert(0, correo)
    app.campo_contrasena.insert(0, contrasena)
    app.entrar()


def pantalla_actual():
    return app.contenido.winfo_children()[-1]


def paso_login():
    app.campo_correo.insert(0, "rh@teocintle.example")
    foto("01_inicio_de_sesion")


def paso_inicio():
    entrar("direccion@teocintle.example", "Direccion2026")
    foto("02_inicio_direccion")


def paso_empleados():
    entrar("rh@teocintle.example", "Personal2026rh")
    app.abrir("Empleados", principal.PantallaEmpleados)
    foto("03_empleados_lista")


def paso_formulario():
    from ventanas.pantalla_empleados import Formulario
    pantalla = pantalla_actual()
    ventana = Formulario(pantalla, pantalla.empleados, pantalla.catalogos, 8, al_guardar=pantalla.cargar)
    ventana.update()
    app.after(300)
    ventana.update()
    capturar(ventana.winfo_id(), DESTINO / "04_empleado_formulario.png")
    ventana.destroy()


def paso_incidencias():
    app.abrir("Incidencias", principal.PantallaIncidencias)
    foto("05_incidencias_rh")


def paso_nomina():
    entrar("nominas@teocintle.example", "Nominas2026raya")
    app.abrir("Nómina", principal.PantallaNomina)
    pantalla = pantalla_actual()
    pantalla.tabla_periodos.selection_set("1")          # la semana 42
    app.update()                                         # que se procese el evento de selección ANTES
    recibos = pantalla.tabla_recibos.get_children()
    if recibos:
        pantalla.tabla_recibos.selection_set(recibos[4])
        pantalla.tabla_recibos.see(recibos[4])
        app.update()
    foto("06_nomina_periodo_y_desglose")


def paso_autorizacion():
    """Nóminas calcula y envía la semana 43; Dirección la ve con los botones Autorizar / Rechazar."""
    from raya.nomina import Nomina
    nominas = Nomina(app.sesion)
    estados = {p[0]: p[7] for p in nominas.periodos()}
    if estados.get(3) in ("ABIERTO", "CALCULADO"):
        nominas.calcular(3)
        nominas.enviar_a_autorizacion(3)
    entrar("direccion@teocintle.example", "Direccion2026")
    app.abrir("Nómina", principal.PantallaNomina)
    pantalla = pantalla_actual()
    pantalla.tabla_periodos.selection_set("3")
    pantalla.elegir_periodo()
    foto("07_autorizacion_direccion")


def paso_reportes():
    entrar("finanzas@teocintle.example", "Finanzas2026raya")
    app.abrir("Reportes", principal.PantallaReportes)
    foto("08_reportes_finanzas")


def paso_supervisor():
    entrar("supervisor.planta@teocintle.example", "Planta2026sup")
    foto("09_menu_supervisor")
    app.destroy()


pasos = [paso_login, paso_inicio, paso_empleados, paso_formulario, paso_incidencias, paso_nomina, paso_autorizacion,
         paso_reportes, paso_supervisor]


def siguiente(indice=0):
    if indice < len(pasos):
        try:
            pasos[indice]()
        except Exception as error:          # que un paso fallido no deje la ventana abierta para siempre
            print("FALLÓ", pasos[indice].__name__, error)
            app.destroy()
            return
        if indice + 1 < len(pasos):
            app.after(900, lambda: siguiente(indice + 1))


app.after(1200, siguiente)
app.mainloop()
print("Capturas en", DESTINO)
