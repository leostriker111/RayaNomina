"""
Inicio de sesión y recuperación de contraseña por código (RF-USR-01/02, entrevista pregunta 50).
Usa un usuario temporal que se borra al final. Necesita la base de prueba.
"""
import email
from email import policy

import psycopg
import pytest

from raya import ajustes
from raya.acceso import Acceso, ErrorDeAcceso

CORREO = "recupera.prueba@teocintle.example"
INICIAL = "Inicial2026abc"


@pytest.fixture
def usuario():
    try:
        acceso = Acceso()
        acceso.registrar(CORREO, "Prueba de recuperación", INICIAL, 6, 1, debe_cambiar=False)
    except psycopg.OperationalError:
        pytest.skip("PostgreSQL no está disponible")
    yield acceso
    with psycopg.connect(dbname="nomina_acceso", user="postgres", host="localhost") as conexion:
        conexion.execute("DELETE FROM intento_acceso WHERE correo_intentado = %s", (CORREO,))
        conexion.execute("DELETE FROM usuario WHERE correo = %s", (CORREO,))


def _ultimo_codigo():
    """El código viaja en el asunto del correo; en modo de pruebas el correo está en el buzón."""
    carpeta = ajustes.BUZON_PRUEBAS / CORREO
    ultimo = max(carpeta.glob("*.eml"), key=lambda ruta: ruta.stat().st_mtime)
    mensaje = email.message_from_bytes(ultimo.read_bytes(), policy=policy.default)
    return mensaje["Subject"].split(":")[-1].strip()


def test_contrasena_mala_no_dice_si_el_correo_existe(usuario):
    with pytest.raises(ErrorDeAcceso, match="Correo o contraseña incorrectos"):
        usuario.entrar(CORREO, "OtraCosa2026")
    with pytest.raises(ErrorDeAcceso, match="Correo o contraseña incorrectos"):
        usuario.entrar("nadie@teocintle.example", "OtraCosa2026")


def test_cinco_fallos_bloquean_la_cuenta(usuario):
    for _ in range(5):
        with pytest.raises(ErrorDeAcceso):
            usuario.entrar(CORREO, "Equivocada2026")
    # Ni con la contraseña correcta entra mientras dure el bloqueo
    with pytest.raises(ErrorDeAcceso, match="Demasiados intentos"):
        usuario.entrar(CORREO, INICIAL)


def test_correo_inexistente_no_manda_nada(usuario):
    assert usuario.solicitar_codigo("nadie@teocintle.example") is None


def test_recuperar_con_codigo(usuario):
    if ajustes.SMTP is not None:
        pytest.skip("Con correo real configurado el código no queda en el buzón de pruebas")
    assert usuario.solicitar_codigo(CORREO) == "PRUEBA"
    codigo = _ultimo_codigo()
    assert len(codigo) == 6 and codigo.isdigit()
    with pytest.raises(ErrorDeAcceso, match="no es válido"):
        usuario.restablecer_con_codigo(CORREO, "000000" if codigo != "000000" else "111111", "Nueva2026abcd")
    usuario.restablecer_con_codigo(CORREO, codigo, "Nueva2026abcd")
    assert usuario.entrar(CORREO, "Nueva2026abcd").correo == CORREO
    with pytest.raises(ErrorDeAcceso, match="no es válido"):             # el código ya se usó
        usuario.restablecer_con_codigo(CORREO, codigo, "Otra2026abcde")


def test_el_codigo_se_guarda_como_hash(usuario):
    usuario.solicitar_codigo(CORREO)
    with psycopg.connect(dbname="nomina_acceso", user="postgres", host="localhost") as conexion:
        (guardado,) = conexion.execute(
            "SELECT c.hash_codigo FROM codigo_recuperacion c JOIN usuario u USING (id_usuario) WHERE u.correo = %s "
            "ORDER BY c.creado_en DESC LIMIT 1", (CORREO,)).fetchone()
    assert guardado.startswith("$argon2id$") and _ultimo_codigo() not in guardado
