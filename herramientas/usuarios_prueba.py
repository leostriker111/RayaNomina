"""
La lista de usuarios de la DEMOSTRACIÓN, en un solo lugar. La usan:
  * crear_usuarios_prueba.py   (desarrollo: los da de alta en la base)
  * preparar_instalacion.py    (instalador: los convierte en SQL con su hash)

(correo, nombre, contraseña, rol, empresa, empleado). Las contraseñas existen solo para
el laboratorio y están también en CONTRASENAS_DE_PRUEBA.md. En una instalación real no
existen: el Proveedor crea los usuarios y el sistema genera una contraseña temporal.
"""
USUARIOS = [
    ("soporte@raya.example", "Soporte Raya", "Soporte2026raya", 1, None, None),
    ("direccion@teocintle.example", "Dirección General", "Direccion2026", 2, 1, 1),
    ("rh@teocintle.example", "Recursos Humanos", "Personal2026rh", 3, 1, 3),
    ("nominas@teocintle.example", "Nóminas", "Nominas2026raya", 4, 1, 4),
    ("supervisor.planta@teocintle.example", "Supervisión de Planta", "Planta2026sup", 5, 1, 7),
    ("supervisor.reparto@teocintle.example", "Supervisión de Reparto", "Reparto2026sup", 5, 1, 22),
    ("gerente.centro@teocintle.example", "Gerencia Sucursal Centro", "Centro2026ger", 5, 1, 28),
    ("gerente.angelopolis@teocintle.example", "Gerencia Sucursal Angelópolis", "Angelopolis2026", 5, 1, 33),
    ("gerente.cholula@teocintle.example", "Gerencia Sucursal Cholula", "Cholula2026ger", 5, 1, 37),
    ("finanzas@teocintle.example", "Finanzas", "Finanzas2026raya", 6, 1, 2),
    ("empleado@teocintle.example", "Empleado de prueba", "Empleado2026demo", 7, 1, 10),
]
