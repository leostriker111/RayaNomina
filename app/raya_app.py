"""
Punto de arranque de Raya.

    python app/raya_app.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ventanas.principal import Aplicacion  # noqa: E402

if __name__ == "__main__":
    Aplicacion().mainloop()
