"""
Punto de arranque de Raya.

    python app/raya_app.py                  (desarrollo)
    Raya.exe                                (instalado)
    Raya.exe --diagnostico                  revisa la instalación y deja diagnostico.txt

El diagnóstico existe para soporte: cuando "no abre" o "no timbra", dice en un archivo
qué falta (la base, los esquemas del SAT, el certificado del PAC...) sin tener que abrir
la aplicación ni leer código.
"""
import ctypes
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from raya import ajustes  # noqa: E402


def diagnostico():
    import psycopg
    renglones = [f"Diagnóstico de Raya · {datetime.now():%Y-%m-%d %H:%M}",
                 f"Empaquetado: {ajustes.EMPAQUETADO}", f"Recursos: {ajustes.RECURSOS}", f"Datos: {ajustes.DATOS}",
                 f"raya.ini: {'sí' if ajustes.ARCHIVO_INI.exists() else 'no (valores por omisión)'}",
                 f"libpq de psycopg: {psycopg.pq.__impl__} {psycopg.pq.version()}"]
    for nombre, conexion in (("nomina", ajustes.BASE_NOMINA), ("nomina_acceso", ajustes.BASE_ACCESO)):
        try:
            with psycopg.connect(**conexion) as c:
                tablas = c.execute("SELECT count(*) FROM information_schema.tables "
                                   "WHERE table_schema = 'public'").fetchone()[0]
            renglones.append(f"Base {nombre}: conecta ({tablas} tablas)")
        except psycopg.Error as error:
            renglones.append(f"Base {nombre}: NO conecta: {str(error).strip()}")
    renglones.append(f"Esquemas del SAT: {'sí' if (ajustes.SAT / 'cfdv40.xsd').exists() else 'NO'} ({ajustes.SAT})")
    pac = ajustes.ALMACEN / "_pac_pruebas" / "pac.key"
    renglones.append(f"Certificado del PAC simulado: {'sí' if pac.exists() else 'NO'} ({pac.parent})")
    renglones.append(f"Correo: {'REAL por ' + ajustes.SMTP['servidor'] if ajustes.SMTP else 'PRUEBA (buzón local)'}")
    try:
        ajustes.ALMACEN.mkdir(parents=True, exist_ok=True)
        prueba = ajustes.ALMACEN / ".prueba_de_escritura"
        prueba.write_text("ok")
        prueba.unlink()
        renglones.append(f"Almacén: se puede escribir ({ajustes.ALMACEN})")
    except OSError as error:
        renglones.append(f"Almacén: NO se puede escribir: {error}")
    destino = ajustes.DATOS / "diagnostico.txt"
    destino.write_text("\n".join(renglones) + "\n", encoding="utf-8")
    return destino


if __name__ == "__main__":
    ajustes.DATOS.mkdir(parents=True, exist_ok=True)
    if "--diagnostico" in sys.argv:
        print(diagnostico())
        sys.exit(0)
    # Sin este identificador, Windows agrupa la ventana con "Python" y muestra su ícono
    # en la barra de tareas en vez del de Raya.
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("RayaSoftware.Raya.Nomina")
    except (AttributeError, OSError):
        pass
    from ventanas.principal import Aplicacion
    Aplicacion().mainloop()
