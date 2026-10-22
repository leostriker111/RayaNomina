# Contraseñas de prueba de Raya

Solo para la **demostración**. En la base de datos ninguna de estas contraseñas está
guardada: solo su hash Argon2id, del cual no se puede obtener la contraseña. Por eso se
anotan aquí, en un archivo aparte, únicamente para poder probar el sistema.

En una instalación real este archivo no existe: el Proveedor crea a cada usuario, el
sistema genera una contraseña temporal y el usuario la cambia en su primer acceso. Si
alguien la olvida, la restablece con un código que le llega a su correo.

| Usuario (correo) | Contraseña | Rol | Qué puede hacer |
|---|---|---|---|
| soporte@raya.example | Soporte2026raya | Proveedor | Registrar la empresa, su CSD y los usuarios |
| direccion@teocintle.example | Direccion2026 | Dirección | Ver todo, autorizar o rechazar cada nómina |
| rh@teocintle.example | Personal2026rh | Recursos Humanos | Empleados, contratos, catálogos; aprobar incidencias |
| nominas@teocintle.example | Nominas2026raya | Nóminas | Calcular, dispersar, timbrar y cerrar |
| supervisor.planta@teocintle.example | Planta2026sup | Supervisor | Capturar incidencias de la planta |
| supervisor.reparto@teocintle.example | Reparto2026sup | Supervisor | Capturar incidencias de reparto |
| gerente.centro@teocintle.example | Centro2026ger | Supervisor | Sucursal Centro |
| gerente.angelopolis@teocintle.example | Angelopolis2026 | Supervisor | Sucursal Angelópolis |
| gerente.cholula@teocintle.example | Cholula2026ger | Supervisor | Sucursal Cholula |
| finanzas@teocintle.example | Finanzas2026raya | Finanzas | Reportes de costo |
| empleado@teocintle.example | Empleado2026demo | Empleado | Sus propios recibos |

**Contraseña de la llave del CSD de prueba** (se pide al timbrar y al registrar el
certificado): `12345678a`, la misma convención que usa el SAT en sus certificados públicos
de prueba.

**Usuario de la base de datos** que usa la aplicación: `raya_app` con contraseña
`cambia_esta_clave` (se define en `bd/00_crear_bases.sql` y en `raya.ini`). En una
instalación real se cambia en los dos lugares.
