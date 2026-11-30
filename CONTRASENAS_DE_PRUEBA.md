# Contraseñas de prueba de Raya 2.0

Solo para la **demostración**. En la base no está guardada ninguna de estas contraseñas: solo su
hash Argon2id, del cual no se puede sacar la contraseña. Por eso se anotan aquí, aparte.

| Correo | Contraseña | Rol | Qué hace |
|---|---|---|---|
| direccion@teocintle.example | Direccion2026 | Dirección | Ve todo; autoriza o rechaza cada semana |
| rh@teocintle.example | RecursosH2026 | Recursos Humanos | Empleados, descuentos, accesos; aprueba incidencias |
| nominas@teocintle.example | Nominas2026x | Nóminas | Abre, calcula, paga y timbra cada semana |
| supervisor@teocintle.example | Supervisor2026 | Supervisión | Captura faltas, incapacidades y horas extra |
| luis.jimenez5@teocintle.example | Empleado2026 | Empleado | Ve sus recibos (maestro panadero, sindicalizado) |
| laura.flores10@teocintle.example | Empleado2026 | Empleado | Ve sus recibos (panadera, tuvo horas extra) |
| silvia.rodriguez18@teocintle.example | Empleado2026 | Empleado | Ve sus recibos (gana el salario mínimo) |

Base de datos: `raya` · usuario de la aplicación `raya_app` / `raya_app_2026`.

Recuperar contraseña: «Olvidé mi contraseña» → el código llega a la carpeta `salidas\buzon`
(instalado: `%LOCALAPPDATA%\Raya\salidas\buzon`) como archivo `.eml`.
