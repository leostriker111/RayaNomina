"""
Conexión a PostgreSQL. Tres funciones y nada más:

    filas = consultar(consultas.LISTAR_AREAS)                    -> lista de diccionarios
    fila  = consultar_uno(consultas.EMPLEADO_POR_ID, {"id_empleado": 7})   -> diccionario o None
    with transaccion(id_usuario=3) as cur:                        -> varias escrituras juntas
        cur.execute(consultas.INSERTAR_EMPLEADO, datos)

Por qué una TRANSACCIÓN para escribir: si algo falla a la mitad (por ejemplo al guardar
el recibo 12 de 40), se deshace todo y la base queda como estaba. Nunca queda una semana
"a medio calcular".
"""
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from raya import config


def conectar():
    return psycopg.connect(**config.CONEXION, row_factory=dict_row)


def consultar(sql, parametros=None):
    with conectar() as conexion:
        return conexion.execute(sql, parametros or {}).fetchall()


def consultar_uno(sql, parametros=None):
    with conectar() as conexion:
        return conexion.execute(sql, parametros or {}).fetchone()


@contextmanager
def transaccion(id_usuario=None):
    """
    Abre una transacción. Al salir del "with" sin error se confirma (COMMIT); con error se
    deshace (ROLLBACK). id_usuario se le pasa a la base para que la bitácora sepa quién fue
    (los triggers lo leen con current_setting('raya.id_usuario')).
    """
    with conectar() as conexion:
        with conexion.transaction():
            with conexion.cursor() as cursor:
                if id_usuario is not None:
                    cursor.execute("SELECT set_config('raya.id_usuario', %s, true)", (str(id_usuario),))
                yield cursor


def mensaje_de_error(error):
    """El texto que ve el usuario cuando la base rechaza algo (un CHECK, un trigger, un UNIQUE)."""
    if isinstance(error, psycopg.errors.UniqueViolation):
        detalle = getattr(error.diag, "message_detail", "") or ""
        return "Ya existe un registro con ese dato. " + detalle.replace("Key ", "Llave ").replace("already exists", "ya existe")
    if isinstance(error, psycopg.errors.CheckViolation) and getattr(error.diag, "constraint_name", None):
        return f"La base rechazó el dato (regla {error.diag.constraint_name})."
    principal = getattr(getattr(error, "diag", None), "message_primary", None)
    return principal or str(error).splitlines()[0]
