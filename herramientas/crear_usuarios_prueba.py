"""
Crea los usuarios de PRUEBA de Raya, uno o más por rol, en la base nomina_acceso.

    python herramientas/crear_usuarios_prueba.py

Las contraseñas de abajo existen solo para el laboratorio. En una instalación
real no existen: cada persona pone la suya en su primer acceso.

  id  correo                                 contraseña         rol          empleado
  1   soporte@raya.example                   Soporte2026raya    PROVEEDOR    -
  2   direccion@teocintle.example            Direccion2026      DIRECCION    1
  3   rh@teocintle.example                   Personal2026rh     RH           3
  4   nominas@teocintle.example              Nominas2026raya    NOMINAS      4
  5   supervisor.planta@teocintle.example    Planta2026sup      SUPERVISOR   7
  6   supervisor.reparto@teocintle.example   Reparto2026sup     SUPERVISOR   22
  7   gerente.centro@teocintle.example       Centro2026ger      SUPERVISOR   28
  8   gerente.angelopolis@teocintle.example  Angelopolis2026    SUPERVISOR   33
  9   gerente.cholula@teocintle.example      Cholula2026ger     SUPERVISOR   37
  10  finanzas@teocintle.example             Finanzas2026raya   FINANZAS     2
  11  empleado@teocintle.example             Empleado2026demo   EMPLEADO     10

Se crean en este orden porque los id 5 a 9 son los supervisores que
bd/06_datos_prueba.sql ya liga a sus áreas (tabla area_supervisor).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from raya.acceso import Acceso  # noqa: E402
from usuarios_prueba import USUARIOS  # noqa: E402

acceso = Acceso()
for correo, nombre, contrasena, rol, empresa, empleado in USUARIOS:
    # debe_cambiar=False: son de prueba, para no pedir cambio en cada demostración
    id_usuario = acceso.registrar(correo, nombre, contrasena, rol, empresa, empleado, debe_cambiar=False)
    print(f"{id_usuario:3}  {correo}")
