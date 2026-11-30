"""
Servidor MCP de brModelo (edición CASE): deja que Claude (o cualquier cliente MCP) maneje
brModelo como si estuviera sentado frente a él.

Cómo funciona: la edición CASE de brModelo abre un "puerto de control" en 127.0.0.1:47800
(casemx/ServidorCase.java). Este archivo solo traduce cada herramienta MCP a una petición a
ese puerto. Si brModelo no está abierto, lo abre.

Registrar en Claude Code (una vez):
    claude mcp add brmodelo --scope user -- python "<ruta>\\case\\mcp\\brmodelo_mcp.py"

Por qué un puerto propio y no un MCP "de pantalla" (de los que mueven el mouse): brModelo es
una aplicación Java y las herramientas de control de pantalla no ven sus botones. Con el
puerto, Claude trabaja con el modelo de datos de verdad (tablas, llaves) y no con píxeles.
"""
import json
import os
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from mcp.server.mcpserver import MCPServer

PUERTO = "http://127.0.0.1:47800"
servidor = MCPServer("brmodelo", instructions=(
    "Controla brModelo (herramienta CASE de modelado de bases de datos). Flujo típico: "
    "abrir(ruta del conceptual .xml/.brM3) -> convertir_a_logico() -> revisar_modelo() -> "
    "generar_sql(id del manejador; ver manejadores(): postgresql, sqlserver, oracle, mysql, hana, db2, "
    "sqlite...), generar_nosql(), generar_python(), "
    "diccionario_de_datos(). guardar_imagen() exporta el diagrama actual como PNG."))


def _jar():
    """Dónde está brModelo.jar: variable BRMODELO_JAR, la instalación o el taller de compilación."""
    candidatos = [os.environ.get("BRMODELO_JAR", ""),
                  str(Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "brModeloCASE" / "brModelo.jar"),
                  str(Path(os.environ.get("LOCALAPPDATA", "")) / "brModeloTaller" / "dist" / "brModelo.jar")]
    for c in candidatos:
        if c and Path(c).exists():
            return Path(c)
    raise RuntimeError("No encuentro brModelo.jar. Instale brModelo CASE o defina BRMODELO_JAR.")


def _pedir(ruta, cuerpo=None, intentos=2):
    datos = None if cuerpo is None else json.dumps(cuerpo).encode("utf-8")
    peticion = urllib.request.Request(PUERTO + ruta, data=datos, method="POST" if datos is not None else "GET",
                                      headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(peticion, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return json.loads(e.read().decode("utf-8"))
    except urllib.error.URLError:
        if intentos <= 0:
            raise RuntimeError("brModelo no responde en el puerto 47800.")
        _abrir_brmodelo()
        return _pedir(ruta, cuerpo, intentos - 1)


def _abrir_brmodelo():
    instalado = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "brModeloCASE" / "brModeloCASE.exe"
    if instalado.exists():                       # instalado con Raya: trae su propio Java
        comando, carpeta = [str(instalado), "--sin-preguntas"], instalado.parent
    else:
        jar = _jar()
        comando, carpeta = ["javaw", "-jar", str(jar), "--sin-preguntas"], jar.parent
    subprocess.Popen(comando, cwd=str(carpeta), creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))
    for _ in range(30):
        time.sleep(1)
        try:
            urllib.request.urlopen(PUERTO + "/estado", timeout=2)
            return
        except OSError:
            pass
    raise RuntimeError("brModelo no arrancó en 30 segundos.")


@servidor.tool()
def estado() -> dict:
    """Qué diagramas están abiertos en brModelo y cuál es el actual."""
    return _pedir("/estado")


@servidor.tool()
def abrir(ruta: str) -> dict:
    """Abre un diagrama (.brM3 o .xml de brModelo). Cierra sin preguntar lo que estaba abierto."""
    return _pedir("/abrir", {"ruta": str(Path(ruta).resolve())})


@servidor.tool()
def cambiar_a(tipo: str) -> dict:
    """Pone al frente el diagrama 'conceptual' o el 'logico'."""
    return _pedir("/cambiar", {"tipo": tipo})


@servidor.tool()
def convertir_a_logico() -> dict:
    """Convierte el modelo conceptual actual (E-R) al lógico (relacional) sin preguntas.
    Regresa cada decisión tomada y cada conflicto resuelto, y el modelo lógico resultante."""
    return _pedir("/convertir", {})


@servidor.tool()
def leer_modelo() -> dict:
    """El modelo lógico abierto: tablas, columnas, tipos, llaves primarias y foráneas."""
    return _pedir("/modelo")


@servidor.tool()
def revisar_modelo() -> dict:
    """Errores (impiden generar código) y avisos (posibles datos repetidos, nombres) del modelo lógico."""
    return _pedir("/validar")


@servidor.tool()
def manejadores() -> dict:
    """Los 21 manejadores para los que se genera SQL (la lista de SAP PowerDesigner): id y nombre."""
    return _pedir("/manejadores")


@servidor.tool()
def generar_sql(manejador: str = "postgresql") -> str:
    """Script de creación (DDL) para un manejador. Ids: redshift, hive, firebird, greenplum, db2, db2zos,
    informix, netezza, mariadb, access, azure, sqlserver, mysql, oracle, postgresql, ase, hana,
    sqlanywhere, sqlite, teradata, ansi. También acepta apodos como 'mssql', 'sybase' o 'postgres'."""
    respuesta = _pedir("/sql?manejador=" + urllib.parse.quote(manejador))
    return respuesta.get("texto") or respuesta.get("error", "")


@servidor.tool()
def generar_nosql() -> str:
    """Transición a un modelo de documentos (MongoDB): colecciones, validadores e incrustaciones."""
    return _pedir("/nosql").get("texto", "")


@servidor.tool()
def generar_python() -> str:
    """Clases de datos y consultas SQL (como cadenas con nombre) para usar con psycopg."""
    return _pedir("/python").get("texto", "")


@servidor.tool()
def diccionario_de_datos() -> str:
    """Diccionario de datos en Markdown."""
    return _pedir("/diccionario").get("texto", "")


@servidor.tool()
def guardar_imagen(ruta: str) -> dict:
    """Guarda el diagrama actual como PNG."""
    return _pedir("/imagen", {"ruta": str(Path(ruta).resolve())})


@servidor.tool()
def guardar(ruta: str) -> dict:
    """Guarda el diagrama actual en formato de brModelo (.brM3)."""
    return _pedir("/guardar", {"ruta": str(Path(ruta).resolve())})


if __name__ == "__main__":
    servidor.run()
