"""
Inicio de sesión y permisos (base nomina_acceso).

    acceso = Acceso()
    sesion = acceso.entrar("nominas@teocintle.example", "...")
    sesion.puede("NOMINA_CALCULAR")   -> True / False
"""
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta

import psycopg
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from raya import ajustes
from raya import correo as correo_modulo     # "correo" ya es el nombre del parámetro en todos los métodos


class ErrorDeAcceso(Exception):
    """No se pudo entrar; el texto es el que ve el usuario."""


@dataclass
class Sesion:
    id_usuario: int
    nombre: str
    correo: str
    rol: str
    id_empresa: int | None
    id_empleado: int | None
    debe_cambiar_contrasena: bool
    permisos: set = field(default_factory=set)

    def puede(self, clave_permiso):
        """
        Por qué cada pantalla pregunta esto y no el nombre del rol: si mañana el
        cliente quiere que Finanzas también autorice, se agrega el permiso al rol
        en la base y no se toca código.
        """
        return clave_permiso in self.permisos


class Acceso:
    def __init__(self):
        self.hasher = PasswordHasher()          # Argon2id, parámetros de RFC 9106

    def registrar(self, correo, nombre, contrasena, id_rol, id_empresa=None, id_empleado=None,
                  debe_cambiar=True):
        """
        Da de alta (o actualiza) un usuario guardando SOLO el hash de su contraseña.
        Si se guardara la contraseña, cualquiera con acceso a la base o a un respaldo
        la vería. Con el hash, ni el administrador puede leerla.
        """
        validar_contrasena(contrasena)
        with psycopg.connect(**ajustes.BASE_ACCESO) as conexion:
            fila = conexion.execute(
                "INSERT INTO usuario (correo, nombre, hash_contrasena, id_rol, id_empresa, id_empleado, "
                "                     debe_cambiar_contrasena) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s) "
                "ON CONFLICT (correo) DO UPDATE SET hash_contrasena = EXCLUDED.hash_contrasena, "
                "    nombre = EXCLUDED.nombre, id_rol = EXCLUDED.id_rol "
                "RETURNING id_usuario",
                (correo.strip().lower(), nombre, self.hasher.hash(contrasena), id_rol, id_empresa,
                 id_empleado, debe_cambiar),
            ).fetchone()
        return fila[0]

    def entrar(self, correo, contrasena):
        """
        Mismo mensaje para "no existe" y "contraseña mala": si fueran distintos, un
        atacante sabría qué correos existen. Tras 5 fallos se bloquea 15 minutos,
        para que probar contraseñas a lo bruto sea imposible en la práctica.
        """
        correo = correo.strip().lower()
        with psycopg.connect(**ajustes.BASE_ACCESO) as conexion:
            fila = conexion.execute(
                "SELECT u.id_usuario, u.nombre, u.hash_contrasena, u.activo, u.intentos_fallidos, "
                "       u.bloqueado_hasta, r.nombre, u.id_empresa, u.id_empleado, u.debe_cambiar_contrasena "
                "FROM usuario u JOIN rol r ON r.id_rol = u.id_rol WHERE u.correo = %s",
                (correo,),
            ).fetchone()
            if fila is None:
                self._anotar(conexion, correo, None, False, "correo no registrado")
                raise ErrorDeAcceso("Correo o contraseña incorrectos.")
            (id_usuario, nombre, hash_guardado, activo, intentos, bloqueado_hasta,
             rol, id_empresa, id_empleado, debe_cambiar) = fila

            if not activo:
                self._anotar(conexion, correo, id_usuario, False, "usuario desactivado")
                raise ErrorDeAcceso("Usuario desactivado. Habla con el administrador.")
            if bloqueado_hasta is not None and bloqueado_hasta > datetime.now():
                self._anotar(conexion, correo, id_usuario, False, "intento durante bloqueo")
                minutos = int((bloqueado_hasta - datetime.now()).total_seconds() // 60) + 1
                raise ErrorDeAcceso(f"Demasiados intentos. Espera {minutos} minuto(s).")
            try:
                self.hasher.verify(hash_guardado, contrasena)
            except (VerifyMismatchError, InvalidHashError):
                self._sumar_fallo(conexion, id_usuario, intentos)
                self._anotar(conexion, correo, id_usuario, False, "contraseña incorrecta")
                raise ErrorDeAcceso("Correo o contraseña incorrectos.")

            if self.hasher.check_needs_rehash(hash_guardado):
                conexion.execute("UPDATE usuario SET hash_contrasena = %s WHERE id_usuario = %s",
                                 (self.hasher.hash(contrasena), id_usuario))
            conexion.execute("UPDATE usuario SET intentos_fallidos = 0, bloqueado_hasta = NULL, "
                             "ultimo_acceso = now() WHERE id_usuario = %s", (id_usuario,))
            self._anotar(conexion, correo, id_usuario, True, "acceso correcto")
            permisos = {clave for (clave,) in conexion.execute(
                "SELECT rp.clave_permiso FROM rol_permiso rp JOIN usuario u ON u.id_rol = rp.id_rol "
                "WHERE u.id_usuario = %s", (id_usuario,))}
        return Sesion(id_usuario, nombre, correo, rol, id_empresa, id_empleado, debe_cambiar, permisos)

    def cambiar_contrasena(self, id_usuario, actual, nueva):
        """RF-USR-04: obligatorio en el primer acceso; se comprueba la actual antes de cambiarla."""
        validar_contrasena(nueva)
        with psycopg.connect(**ajustes.BASE_ACCESO) as conexion:
            (hash_guardado,) = conexion.execute(
                "SELECT hash_contrasena FROM usuario WHERE id_usuario = %s", (id_usuario,)).fetchone()
            try:
                self.hasher.verify(hash_guardado, actual)
            except (VerifyMismatchError, InvalidHashError):
                raise ErrorDeAcceso("La contraseña actual no es correcta.")
            conexion.execute("UPDATE usuario SET hash_contrasena = %s, debe_cambiar_contrasena = FALSE "
                             "WHERE id_usuario = %s", (self.hasher.hash(nueva), id_usuario))

    # ------------------------------------------------------------------ recuperación por código
    def solicitar_codigo(self, correo):
        """
        "Olvidé mi contraseña", paso 1: manda un código de 6 dígitos al correo del usuario.
        Responde SIEMPRE lo mismo, exista o no el correo, por la misma razón que entrar():
        si respondiera distinto, serviría para averiguar qué correos están registrados.
        Regresa el modo de entrega ('REAL', 'PRUEBA' o None si no se envió nada).
        """
        correo = correo.strip().lower()
        with psycopg.connect(**ajustes.BASE_ACCESO) as conexion:
            fila = conexion.execute("SELECT id_usuario, nombre FROM usuario WHERE correo = %s AND activo",
                                    (correo,)).fetchone()
            if fila is None:
                self._anotar(conexion, correo, None, False, "código pedido: correo no registrado")
                return None
            id_usuario, nombre = fila
            codigo = f"{secrets.randbelow(1_000_000):06d}"       # secrets: azar criptográfico, no random
            conexion.execute("UPDATE codigo_recuperacion SET usado = TRUE WHERE id_usuario = %s AND NOT usado",
                             (id_usuario,))                         # solo vale el último código
            conexion.execute(
                "INSERT INTO codigo_recuperacion (id_usuario, hash_codigo, vence_en) "
                "VALUES (%s, %s, now() + make_interval(mins => %s))",
                (id_usuario, self.hasher.hash(codigo), ajustes.MINUTOS_DE_VIGENCIA_DEL_CODIGO))
            self._anotar(conexion, correo, id_usuario, False, "código de recuperación enviado")
        mensaje = correo_modulo.correo_de_codigo(nombre, correo, codigo, ajustes.MINUTOS_DE_VIGENCIA_DEL_CODIGO)
        modo, _, _ = correo_modulo.entregar(mensaje, correo)
        return modo

    def restablecer_con_codigo(self, correo, codigo, nueva):
        """Paso 2: si el código es el último, no ha vencido y no se ha usado, cambia la contraseña."""
        validar_contrasena(nueva)
        correo = correo.strip().lower()
        with psycopg.connect(**ajustes.BASE_ACCESO) as conexion:
            fila = conexion.execute(
                "SELECT c.id_codigo, c.hash_codigo, c.intentos, u.id_usuario FROM codigo_recuperacion c "
                "JOIN usuario u USING (id_usuario) WHERE u.correo = %s AND NOT c.usado AND c.vence_en > now() "
                "ORDER BY c.creado_en DESC LIMIT 1", (correo,)).fetchone()
            if fila is None:
                raise ErrorDeAcceso("El código no es válido o ya venció. Pide uno nuevo.")
            id_codigo, hash_codigo, intentos, id_usuario = fila
            try:
                self.hasher.verify(hash_codigo, codigo.strip())
            except (VerifyMismatchError, InvalidHashError):
                intentos += 1
                conexion.execute("UPDATE codigo_recuperacion SET intentos = %s, usado = %s WHERE id_codigo = %s",
                                 (intentos, intentos >= ajustes.INTENTOS_POR_CODIGO, id_codigo))
                conexion.commit()
                raise ErrorDeAcceso("El código no es válido o ya venció. Pide uno nuevo.")
            conexion.execute("UPDATE codigo_recuperacion SET usado = TRUE WHERE id_codigo = %s", (id_codigo,))
            conexion.execute("UPDATE usuario SET hash_contrasena = %s, debe_cambiar_contrasena = FALSE, "
                             "    intentos_fallidos = 0, bloqueado_hasta = NULL WHERE id_usuario = %s",
                             (self.hasher.hash(nueva), id_usuario))
            self._anotar(conexion, correo, id_usuario, True, "contraseña restablecida con código")

    def _sumar_fallo(self, conexion, id_usuario, intentos):
        intentos += 1
        bloqueo = None
        if intentos >= ajustes.INTENTOS_ANTES_DE_BLOQUEAR:
            bloqueo = datetime.now() + timedelta(minutes=ajustes.MINUTOS_DE_BLOQUEO)
            intentos = 0
        conexion.execute("UPDATE usuario SET intentos_fallidos = %s, bloqueado_hasta = %s WHERE id_usuario = %s",
                         (intentos, bloqueo, id_usuario))
        conexion.commit()     # sin esto, el raise que sigue deshace el contador

    def _anotar(self, conexion, correo, id_usuario, exito, motivo):
        conexion.execute("INSERT INTO intento_acceso (correo_intentado, exito, motivo, id_usuario) "
                         "VALUES (%s, %s, %s, %s)", (correo, exito, motivo, id_usuario))
        conexion.commit()     # la bitácora se guarda aunque después se lance un error


def validar_contrasena(contrasena):
    """RF-USR-04: mínimo 10 caracteres, con letras y números."""
    if len(contrasena) < 10:
        raise ErrorDeAcceso("La contraseña debe tener al menos 10 caracteres.")
    if not any(c.isalpha() for c in contrasena) or not any(c.isdigit() for c in contrasena):
        raise ErrorDeAcceso("La contraseña debe tener letras y números.")
