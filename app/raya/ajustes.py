"""
Configuración de Raya. Todo lo que cambia de una instalación a otra vive aquí.

Dos lugares distintos, a propósito:

  RECURSOS  lo que viene con el programa y nunca cambia: esquemas del SAT, logotipos.
            En desarrollo es la carpeta del proyecto; ya instalado es la carpeta interna
            del ejecutable (PyInstaller la llama sys._MEIPASS), que es de solo lectura.
  DATOS     lo que el programa escribe: almacén de archivos, buzón de pruebas y raya.ini.
            En desarrollo es la carpeta del proyecto; instalado es %LOCALAPPDATA%\\Raya,
            porque Archivos de programa no se puede escribir sin permisos de administrador.

raya.ini (en DATOS) permite cambiar sin recompilar la conexión a PostgreSQL, la carpeta
del almacén y el servidor de correo. Si no existe, se usan los valores de abajo.
"""
import configparser
import os
import sys
from pathlib import Path

EMPAQUETADO = getattr(sys, "frozen", False)
RAIZ = Path(__file__).resolve().parent.parent.parent          # carpeta del proyecto (desarrollo)

if EMPAQUETADO:
    RECURSOS = Path(sys._MEIPASS)
    DATOS = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Raya"
    SAT = RECURSOS / "sat"
    LOGO_EMPRESA = RECURSOS / "marca" / "logo_teocintle.png"
    ICONO = RECURSOS / "recursos" / "raya.ico"
else:
    RECURSOS = RAIZ
    DATOS = RAIZ
    SAT = RAIZ / "escolar" / "fuentes_oficiales" / "sat"          # esquemas y XSLT oficiales del SAT
    LOGO_EMPRESA = RAIZ / "profesional" / "marca" / "logo_teocintle.png"
    ICONO = RAIZ / "app" / "recursos" / "raya.ico"

ARCHIVO_INI = DATOS / "raya.ini"
_ini = configparser.ConfigParser()
_ini.read(ARCHIVO_INI, encoding="utf-8")


def _valor(seccion, clave, por_omision):
    return _ini.get(seccion, clave, fallback=por_omision)


# Las dos bases. La app entra como raya_app, que NO es superusuario (ver bd/07 y bd/03).
# connect_timeout: sin él, con PostgreSQL apagado la app tarda 4 minutos en rendirse.
_CONEXION = dict(user=_valor("base", "usuario", "raya_app"), password=_valor("base", "contrasena", "cambia_esta_clave"),
                 host=_valor("base", "servidor", "localhost"), port=int(_valor("base", "puerto", "5432")),
                 connect_timeout=5)
BASE_NOMINA = dict(dbname=_valor("base", "nomina", "nomina"), **_CONEXION)
BASE_ACCESO = dict(dbname=_valor("base", "acceso", "nomina_acceso"), **_CONEXION)

# Almacén de archivos: XML, PDF, expedientes, correos. NUNCA dentro de la base (RNF-08).
ALMACEN = Path(_valor("archivos", "almacen", str(DATOS / "almacen")))
BUZON_PRUEBAS = Path(_valor("archivos", "buzon_pruebas", str(DATOS / "buzon_pruebas")))

# Correo. Sin [correo] en raya.ini todo va al buzón de pruebas (modo PRUEBA).
# Con [correo] se envía de verdad por SMTP (modo REAL). Como los empleados de la demostración
# tienen correos inventados (@teocintle.example, un dominio reservado que no existe),
# 'redirigir_a' manda TODOS los correos reales a una sola bandeja para revisarlos.
SMTP = None
if _ini.has_section("correo") and _ini.get("correo", "servidor", fallback=""):
    SMTP = dict(servidor=_ini.get("correo", "servidor"), puerto=_ini.getint("correo", "puerto", fallback=587),
                usuario=_ini.get("correo", "usuario", fallback=""),
                contrasena=_ini.get("correo", "contrasena", fallback=""),
                remitente=_ini.get("correo", "remitente", fallback=""),
                redirigir_a=_ini.get("correo", "redirigir_a", fallback="").strip())

# El candado de inicio de sesión (RF-USR-02)
INTENTOS_ANTES_DE_BLOQUEAR = 5
MINUTOS_DE_BLOQUEO = 15

# Recuperación de contraseña por código (entrevista, pregunta 50)
MINUTOS_DE_VIGENCIA_DEL_CODIGO = 15
INTENTOS_POR_CODIGO = 3

# Variación de neto contra el periodo anterior que se marca para revisión (RF-CAL-10)
VARIACION_A_REVISAR = 20      # %
