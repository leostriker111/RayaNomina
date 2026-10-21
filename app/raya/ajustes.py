"""
Configuración de Raya. Todo lo que cambia de una instalación a otra vive aquí.
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent

# Las dos bases. La app entra como raya_app, que NO es superusuario (ver bd/07 y bd/03).
# connect_timeout: sin él, con PostgreSQL apagado la app tarda 4 minutos en rendirse.
BASE_NOMINA = dict(dbname="nomina", user="raya_app", password="cambia_esta_clave",
                   host="localhost", port=5432, connect_timeout=5)
BASE_ACCESO = dict(dbname="nomina_acceso", user="raya_app", password="cambia_esta_clave",
                   host="localhost", port=5432, connect_timeout=5)

# Almacén de archivos: XML, PDF, expedientes, correos. NUNCA dentro de la base (RNF-08).
ALMACEN = RAIZ / "almacen"
BUZON_PRUEBAS = RAIZ / "buzon_pruebas"          # aquí "llegan" los correos: nadie real los recibe

# Esquemas y hojas de transformación oficiales del SAT
SAT = RAIZ / "escolar" / "fuentes_oficiales" / "sat"

# El candado de inicio de sesión (RF-USR-02)
INTENTOS_ANTES_DE_BLOQUEAR = 5
MINUTOS_DE_BLOQUEO = 15

# Variación de neto contra el periodo anterior que se marca para revisión (RF-CAL-10)
VARIACION_A_REVISAR = 20      # %
