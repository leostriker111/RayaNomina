"""
Separación de funciones y datos ajenos (RN-40, RF-REC-04). Necesitan la base de demostración.
Cada prueba entra con el usuario de prueba de un rol y comprueba lo que NO debe poder hacer.
"""
import psycopg
import pytest

from raya.acceso import Acceso
from raya.nomina import ErrorDeNomina, Nomina
from raya.reportes import Reportes


def _entrar(correo, contrasena):
    try:
        return Acceso().entrar(correo, contrasena)
    except psycopg.OperationalError:
        pytest.skip("PostgreSQL no está disponible")


def test_empleado_solo_ve_sus_recibos():
    sesion = _entrar("empleado@teocintle.example", "Empleado2026demo")
    recibos = Nomina(sesion).mis_recibos()
    with psycopg.connect(dbname="nomina", user="postgres", host="localhost") as conexion:
        propios = conexion.execute(
            "SELECT count(*) FROM recibo r JOIN cfdi c ON c.id_recibo = r.id_recibo AND c.estado = 'TIMBRADO' "
            "WHERE r.id_empleado = %s", (sesion.id_empleado,)).fetchone()[0]
    assert len(recibos) == propios


def test_empleado_no_ve_indicadores_de_la_empresa():
    sesion = _entrar("empleado@teocintle.example", "Empleado2026demo")
    with pytest.raises(ErrorDeNomina):
        Reportes(sesion).indicadores()


def test_supervisor_no_ve_el_costo_de_la_nomina():
    sesion = _entrar("supervisor.planta@teocintle.example", "Planta2026sup")
    assert Reportes(sesion).indicadores()["ultimo"] is None


def test_nominas_no_puede_autorizar_su_propio_calculo():
    sesion = _entrar("nominas@teocintle.example", "Nominas2026raya")
    with pytest.raises(ErrorDeNomina, match="NOMINA_AUTORIZAR"):
        Nomina(sesion).autorizar(3)


def test_direccion_no_puede_calcular():
    sesion = _entrar("direccion@teocintle.example", "Direccion2026")
    with pytest.raises(ErrorDeNomina, match="NOMINA_CALCULAR"):
        Nomina(sesion).calcular(3)
