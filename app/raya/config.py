"""
Configuración: a qué base se conecta Raya y dónde guarda sus archivos.

Se puede cambiar sin tocar código con un archivo raya.ini junto al programa (o en
%LOCALAPPDATA%\\Raya), por ejemplo:

    [base]
    servidor = localhost
    puerto = 5432
    base = raya
    usuario = raya_app
    contrasena = raya_app_2026
"""
import configparser
import os
import sys
from pathlib import Path

# Instalado (PyInstaller) los archivos que escribe van a %LOCALAPPDATA%\Raya;
# en desarrollo, a la carpeta del proyecto.
if getattr(sys, "frozen", False):
    CARPETA_DATOS = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Raya"
else:
    CARPETA_DATOS = Path(__file__).resolve().parents[2]

# Lo que viene con el programa (el ícono): junto al código, o dentro del .exe ya instalado
RECURSOS = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1])) / "recursos"

RECIBOS_PDF = CARPETA_DATOS / "salidas" / "recibos"         # PDF de cada recibo
ARCHIVOS_BANCO = CARPETA_DATOS / "salidas" / "banco"        # archivos de pago por banco
BUZON = CARPETA_DATOS / "salidas" / "buzon"                 # correos de prueba (.eml), no se envían

_ini = configparser.ConfigParser()
_ini.read([CARPETA_DATOS / "raya.ini", Path(sys.argv[0]).resolve().parent / "raya.ini"], encoding="utf-8")


def _valor(llave, por_omision):
    return os.environ.get("RAYA_" + llave.upper(), _ini.get("base", llave, fallback=por_omision))


CONEXION = {
    "host": _valor("servidor", "localhost"),
    "port": int(_valor("puerto", "5432")),
    "dbname": _valor("base", "raya"),
    "user": _valor("usuario", "raya_app"),
    "password": _valor("contrasena", "raya_app_2026"),
}

NOMBRE_EMPRESA = "Teocintle Panadería"
RFC_EMPRESA = "TPA190312KD4"
REGISTRO_PATRONAL = "E5412345106"
