"""
Configuración inicial y administración de usuarios (RF-EMP-01..04, CU-17).
Necesitan la base de prueba (herramientas/crear_todo.ps1). Lo que crean, lo borran al final.
"""
import psycopg
import pytest

from raya import ajustes
from raya.acceso import Acceso, Sesion
from raya.configuracion import Configuracion, Usuarios, contrasena_temporal
from raya.nomina import ErrorDeNomina

TODOS = {"EMPRESA_REGISTRAR", "USUARIOS_ADMINISTRAR", "CATALOGOS_EDITAR"}


def _sesion(permisos=TODOS, rol="PROVEEDOR"):
    return Sesion(id_usuario=1, nombre="Soporte", correo="soporte@raya.example", rol=rol, id_empresa=None,
                  id_empleado=None, debe_cambiar_contrasena=False, permisos=set(permisos))


@pytest.fixture
def configuracion():
    try:
        psycopg.connect(**ajustes.BASE_NOMINA).close()
    except psycopg.OperationalError:
        pytest.skip("PostgreSQL no está disponible")
    return Configuracion(_sesion())


def test_rfc_de_persona_fisica_no_sirve_para_la_empresa(configuracion):
    errores = configuracion.validar_empresa({"rfc": "SARL830604BH2", "razon_social": "X", "registro_patronal": "E7012345105",
                                             "codigo_postal": "72000", "clase_riesgo": "2", "prima_riesgo": "2.5",
                                             "tasa_isn": "3", "zona_salarial": "GENERAL"})
    assert any("persona moral" in e for e in errores)


def test_errores_de_empresa_salen_todos_juntos(configuracion):
    errores = configuracion.validar_empresa({"rfc": "XXX", "razon_social": "", "registro_patronal": "123",
                                             "codigo_postal": "7200", "clase_riesgo": "9", "prima_riesgo": "20",
                                             "tasa_isn": "3", "zona_salarial": "OTRA"})
    assert len(errores) >= 6


def test_una_instalacion_una_empresa(configuracion):
    with pytest.raises(ErrorDeNomina, match="ya tiene una empresa"):
        configuracion.registrar_empresa({"rfc": "EKU9003173C9"})


def test_sin_permiso_no_se_registra(configuracion):
    nominas = Configuracion(_sesion(permisos={"NOMINA_CALCULAR"}, rol="NOMINAS"))
    with pytest.raises(ErrorDeNomina, match="no puede cambiar la configuración"):
        nominas.registrar_empresa({})


def test_puesto_debajo_del_minimo_se_rechaza(configuracion):
    with pytest.raises(ErrorDeNomina, match="art. 90"):
        configuracion.crear_puesto("Becario", "02", "200", "300")


def test_turno_nocturno_de_8_horas_se_rechaza(configuracion):
    with pytest.raises(ErrorDeNomina, match="nocturna es de máximo 7"):
        configuracion.crear_turno("Noche larga", "02", "22:00", "06:00", "8")


def test_csd_con_contrasena_equivocada(configuracion):
    carpeta = ajustes.ALMACEN / "MHT150312QK8" / "csd"
    if not (carpeta / "00001000000700000001.key").exists():
        pytest.skip("Faltan los CSD de prueba")
    with pytest.raises(ErrorDeNomina, match="contraseña"):
        configuracion.registrar_csd(carpeta / "00001000000700000001.cer", carpeta / "00001000000700000001.key", "mala")


def test_contrasena_temporal_cumple_la_politica():
    for _ in range(20):
        temporal = contrasena_temporal()
        assert len(temporal) == 12
        assert any(c.isdigit() for c in temporal) and any(c.isalpha() for c in temporal)


def test_usuario_nuevo_entra_con_la_temporal_y_debe_cambiarla(configuracion):
    usuarios = Usuarios(_sesion())
    correo = "prueba.temporal@teocintle.example"
    try:
        _, temporal = usuarios.crear(correo, "Prueba temporal", 6, 1)
        with pytest.raises(ErrorDeNomina, match="Ya existe"):
            usuarios.crear(correo, "Otra vez", 6, 1)           # no sobrescribe a nadie
        sesion = Acceso().entrar(correo, temporal)
        assert sesion.debe_cambiar_contrasena and sesion.rol == "FINANZAS"
    finally:
        with psycopg.connect(dbname="nomina_acceso", user="postgres", host="localhost") as conexion:
            conexion.execute("DELETE FROM intento_acceso WHERE correo_intentado = %s", (correo,))
            conexion.execute("DELETE FROM usuario WHERE correo = %s", (correo,))


def test_direccion_no_puede_crear_proveedores(configuracion):
    usuarios = Usuarios(_sesion(permisos={"USUARIOS_ADMINISTRAR"}, rol="DIRECCION"))
    assert "PROVEEDOR" not in [r[1] for r in usuarios.roles()]
    with pytest.raises(ErrorDeNomina, match="ese rol"):
        usuarios.crear("otro.soporte@raya.example", "Intruso", 1, 1)
