"""
El almacén de archivos (RNF-08).

Por qué los archivos NO van dentro de la base de datos
------------------------------------------------------
Una base de datos es buena para datos chicos que se buscan, se cruzan y se
suman: un salario, una fecha, un RFC. Un PDF o un video son "manchas" de bytes
que nadie consulta por dentro. Si se guardan en la base:
  * cada respaldo de la base crece con todos los PDF (y tarda horas);
  * la memoria del servidor se llena de cosas que nunca se filtran;
  * no se pueden servir ni abrir directo con el programa que les corresponde.
Por eso se guardan en disco, en una carpeta ordenada, y la base guarda solo una
REFERENCIA: dónde está, cuánto pesa, de qué tipo es y su huella SHA-256.

La huella SHA-256 es como la huella digital del archivo: si alguien le cambia un
solo byte (por ejemplo, edita el PDF de un recibo), la huella cambia y verificar()
lo detecta.

Estructura: almacen/<RFC>/<año>/<categoría>/<nombre>
"""
import hashlib
from pathlib import Path

from raya import ajustes


def guardar(conexion, id_empresa, rfc, anio, categoria, nombre, datos, tipo_mime, creado_por=None):
    """
    Escribe el archivo en disco y registra su referencia. Regresa el id_archivo.
    Si ya existía un archivo con la misma ruta (se volvió a generar), se reemplaza.
    """
    relativa = Path(rfc) / str(anio) / categoria.lower() / nombre
    destino = ajustes.ALMACEN / relativa
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(datos)
    (id_archivo,) = conexion.execute(
        "INSERT INTO archivo (id_empresa, categoria, ruta_relativa, nombre_original, tipo_mime, tamano_bytes, "
        "                     sha256, creado_por) VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
        "ON CONFLICT (ruta_relativa) DO UPDATE SET tamano_bytes = EXCLUDED.tamano_bytes, "
        "    sha256 = EXCLUDED.sha256, creado_en = now() "
        "RETURNING id_archivo",
        (id_empresa, categoria, relativa.as_posix(), nombre, tipo_mime, len(datos),
         hashlib.sha256(datos).hexdigest(), creado_por)).fetchone()
    return id_archivo


def ruta(conexion, id_archivo):
    (relativa,) = conexion.execute("SELECT ruta_relativa FROM archivo WHERE id_archivo = %s",
                                   (id_archivo,)).fetchone()
    return ajustes.ALMACEN / relativa


def verificar(conexion, id_archivo):
    """True si el archivo sigue existiendo y nadie lo alteró desde que se guardó."""
    relativa, sha_guardado = conexion.execute(
        "SELECT ruta_relativa, sha256 FROM archivo WHERE id_archivo = %s", (id_archivo,)).fetchone()
    archivo = ajustes.ALMACEN / relativa
    if not archivo.exists():
        return False
    return hashlib.sha256(archivo.read_bytes()).hexdigest() == sha_guardado
