"""
Quién entra y qué puede hacer.

  * Las contraseñas se guardan como HASH Argon2id: ni quien lee la base puede saber la
    contraseña; solo puede comprobar si una contraseña escrita coincide.
  * Tras 5 intentos fallidos la cuenta se bloquea 15 minutos (probar contraseñas a lo
    bruto se vuelve impráctico).
  * Si alguien olvida su contraseña, se le "manda" un código de 6 dígitos que vence en 15
    minutos (en esta versión el correo se deja en la carpeta salidas/buzon, no se envía).
"""
import secrets
from dataclasses import dataclass

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from raya import bd, consultas, documentos

_hasher = PasswordHasher()           # Argon2id con los parámetros recomendados (RFC 9106)

# Qué pantallas ve cada rol. Son 5 roles fijos: no hace falta una tabla para esto.
PERMISOS = {
    "DIRECCION":  {"inicio", "empleados", "nomina", "autorizar", "consultas"},
    "RH":         {"inicio", "empleados", "editar_empleados", "incidencias", "revisar_incidencias", "consultas"},
    "NOMINAS":    {"inicio", "empleados", "nomina", "calcular", "pagar", "consultas"},
    "SUPERVISOR": {"inicio", "incidencias", "capturar_incidencias"},
    "EMPLEADO":   {"mis_recibos"},
}
# RH también puede capturar incidencias (si un supervisor falta); no puede revisar las suyas.
PERMISOS["RH"].add("capturar_incidencias")


class ErrorDeAcceso(Exception):
    """No se pudo entrar; el texto es el que ve el usuario."""


@dataclass
class Sesion:
    id_usuario: int
    nombre: str
    correo: str
    rol: str
    id_empleado: int | None

    def puede(self, permiso):
        # Cualquiera que también sea empleado puede ver sus propios recibos
        if permiso == "mis_recibos" and self.id_empleado is not None:
            return True
        return permiso in PERMISOS.get(self.rol, set())


def hash_de(texto):
    return _hasher.hash(texto)


def coincide(hash_guardado, texto):
    try:
        return _hasher.verify(hash_guardado, texto)
    except (VerifyMismatchError, InvalidHashError):
        return False


def validar_contrasena(contrasena):
    """Mínimo 10 caracteres con letras y números. Regresa el problema o None."""
    if len(contrasena) < 10:
        return "La contraseña debe tener al menos 10 caracteres."
    if not any(c.isdigit() for c in contrasena) or not any(c.isalpha() for c in contrasena):
        return "La contraseña debe tener letras y números."
    return None


def entrar(correo, contrasena):
    """
    Regresa una Sesion o lanza ErrorDeAcceso. El mensaje es el MISMO si el correo no existe o
    la contraseña está mal: si fueran distintos, alguien podría averiguar qué correos existen.
    """
    usuario = bd.consultar_uno(consultas.USUARIO_POR_CORREO, {"correo": correo.strip().lower()})
    if usuario is None:
        raise ErrorDeAcceso("Correo o contraseña incorrectos.")
    if not usuario["activo"]:
        raise ErrorDeAcceso("Esta cuenta está desactivada. Hable con RH.")
    if usuario["esta_bloqueado"]:
        raise ErrorDeAcceso(f"Cuenta bloqueada por intentos fallidos hasta las {usuario['bloqueado_hasta']:%H:%M}.")
    if not coincide(usuario["hash_contrasena"], contrasena):
        with bd.transaccion() as cur:
            cur.execute(consultas.REGISTRAR_INTENTO_FALLIDO, {"id_usuario": usuario["id_usuario"]})
            intentos = cur.fetchone()["intentos_fallidos"]
        if intentos >= 5:
            raise ErrorDeAcceso("Correo o contraseña incorrectos. La cuenta quedó bloqueada 15 minutos.")
        raise ErrorDeAcceso(f"Correo o contraseña incorrectos. Le quedan {5 - intentos} intento(s).")
    with bd.transaccion() as cur:
        cur.execute(consultas.REGISTRAR_ENTRADA_CORRECTA, {"id_usuario": usuario["id_usuario"]})
    return Sesion(usuario["id_usuario"], usuario["nombre"], usuario["correo"], usuario["rol"], usuario["id_empleado"])


def pedir_codigo(correo):
    """
    Genera un código de 6 dígitos, guarda SOLO su hash y "manda" el correo al buzón.
    Si el correo no existe no se dice nada (por la misma razón que en entrar()).
    """
    usuario = bd.consultar_uno(consultas.USUARIO_POR_CORREO, {"correo": correo.strip().lower()})
    if usuario is None or not usuario["activo"]:
        return
    codigo = f"{secrets.randbelow(1_000_000):06d}"
    with bd.transaccion(usuario["id_usuario"]) as cur:
        cur.execute(consultas.GUARDAR_CODIGO_DE_RECUPERACION,
                    {"hash_codigo": hash_de(codigo), "id_usuario": usuario["id_usuario"]})
    documentos.dejar_correo_en_buzon(
        usuario["correo"], "Raya: su código para cambiar la contraseña",
        f"Hola, {usuario['nombre']}.\n\nSu código es {codigo}. Vence en 15 minutos.\n"
        "Si usted no lo pidió, ignore este mensaje.")


def cambiar_con_codigo(correo, codigo, nueva):
    problema = validar_contrasena(nueva)
    if problema:
        raise ErrorDeAcceso(problema)
    usuario = bd.consultar_uno(consultas.USUARIO_POR_CORREO, {"correo": correo.strip().lower()})
    if (usuario is None or not usuario["hash_codigo"] or not usuario["codigo_vigente"]
            or not coincide(usuario["hash_codigo"], codigo.strip())):
        raise ErrorDeAcceso("El código no es válido o ya venció. Pida otro.")
    with bd.transaccion(usuario["id_usuario"]) as cur:
        cur.execute(consultas.CAMBIAR_CONTRASENA,
                    {"hash_contrasena": hash_de(nueva), "id_usuario": usuario["id_usuario"]})


def crear_acceso_de_empleado(empleado, id_usuario_rh):
    """
    Le da a un empleado un usuario para ver sus recibos. Regresa la contraseña temporal
    (se muestra UNA vez en pantalla; en la base solo queda su hash).
    """
    if bd.consultar_uno(consultas.USUARIO_DE_EMPLEADO, {"id_empleado": empleado["id_empleado"]}):
        raise ErrorDeAcceso("Este empleado ya tiene acceso al sistema.")
    temporal = "Raya-" + secrets.token_hex(3) + "1"
    with bd.transaccion(id_usuario_rh) as cur:
        cur.execute(consultas.INSERTAR_USUARIO, {
            "correo": empleado["correo"].lower(), "nombre": f"{empleado['nombre']} {empleado['apellidos']}",
            "hash_contrasena": hash_de(temporal), "rol": "EMPLEADO", "id_empleado": empleado["id_empleado"]})
    return temporal
