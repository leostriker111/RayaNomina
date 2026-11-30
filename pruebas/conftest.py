"""
Prepara las pruebas:
  * hace que encuentren el paquete `raya` (que vive en app/);
  * las que usan la base trabajan en `raya_pruebas`, una copia desechable creada con los mismos
    scripts de bd/ (la base de demostración `raya` no se toca). La aplicación se conecta como
    raya_app, igual que en la vida real: así también se prueban los permisos.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "app"))
os.environ["RAYA_BASE"] = "raya_pruebas"


def correr_sql(base, texto):
    with tempfile.NamedTemporaryFile("w", suffix=".sql", delete=False, encoding="utf-8") as f:
        f.write(texto)
    r = subprocess.run(["psql", "-U", "postgres", "-q", "-v", "ON_ERROR_STOP=1", "-d", base, "-f", f.name],
                       capture_output=True, text=True, encoding="utf-8")
    os.unlink(f.name)
    return r


@pytest.fixture
def base_limpia():
    """Crea raya_pruebas desde cero con las tablas, reglas, vistas y catálogos (sin datos)."""
    crear = (RAIZ / "bd" / "01_crear_base.sql").read_text(encoding="utf-8").replace("DATABASE IF EXISTS raya;", "DATABASE IF EXISTS raya_pruebas;") \
        .replace("CREATE DATABASE raya ", "CREATE DATABASE raya_pruebas ")
    r = correr_sql("postgres", crear)
    if r.returncode != 0:
        pytest.skip("PostgreSQL no está disponible: " + r.stderr[:200])
    for script in ("02_tablas.sql", "03_reglas.sql", "04_vistas_y_permisos.sql", "05_catalogos.sql"):
        texto = (RAIZ / "bd" / script).read_text(encoding="utf-8").replace("DATABASE raya ", "DATABASE raya_pruebas ")
        r = correr_sql("raya_pruebas", texto)
        assert r.returncode == 0, (script, r.stderr)
    yield
