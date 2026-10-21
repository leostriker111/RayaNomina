"""
Pruebas contra la base real (necesitan PostgreSQL prendido y herramientas/crear_todo.ps1 ya corrido).
Si la base no está, se saltan en vez de fallar.
"""
import psycopg
import pytest

from raya import ajustes
from raya.validaciones import clabe_valida, curp_valida, nss_valido, rfc_valido


def _conectar():
    try:
        return psycopg.connect(**ajustes.BASE_NOMINA)
    except psycopg.OperationalError:
        pytest.skip("PostgreSQL no está disponible")


def test_identificadores_de_prueba_son_validos():
    with _conectar() as conexion:
        filas = conexion.execute("SELECT rfc, curp, nss FROM empleado").fetchall()
        cuentas = conexion.execute("SELECT clabe, clave_banco FROM cuenta_pago WHERE metodo = 'TRANSFERENCIA'").fetchall()
    assert len(filas) == 40
    for rfc, curp, nss in filas:
        assert rfc_valido(rfc), rfc
        assert curp_valida(curp), curp
        assert nss_valido(nss), nss
    for clabe, banco in cuentas:
        assert clabe_valida(clabe, banco), clabe


def test_la_auditoria_registro_las_altas():
    with _conectar() as conexion:
        (altas,) = conexion.execute(
            "SELECT count(*) FROM bitacora_auditoria WHERE tabla = 'empleado' AND accion = 'ALTA'").fetchone()
    assert altas == 40


def test_la_app_no_puede_borrar_la_bitacora():
    with _conectar() as conexion:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conexion.execute("DELETE FROM bitacora_auditoria")


def test_la_base_rechaza_un_salario_bajo_la_ley_de_prestaciones():
    # Aguinaldo de 10 días: menos que los 15 de ley (CHECK valor_empresa >= minimo_de_ley)
    with _conectar() as conexion:
        with pytest.raises(psycopg.errors.CheckViolation):
            conexion.execute("UPDATE prestacion SET valor_empresa = 10 WHERE clave = 'AGUINALDO'")
