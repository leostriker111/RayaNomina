"""
Arranque de Raya.

    python app/raya_app.py          (desde el código)
    Raya.exe                        (instalado)
"""
import ctypes
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

if __name__ == "__main__":
    # Sin esto Windows agrupa la ventana con "Python" en la barra de tareas
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Teocintle.Raya.Nomina")
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
    from pantallas.ventana import Aplicacion
    Aplicacion().mainloop()
