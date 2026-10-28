---
title: "Dar de alta con SQL: los queries de demostración en DataGrip"
subtitle: "Una sucursal, un puesto y un trabajador completos, la bitácora que los registra y dos reglas que la base no deja romper"
author: "Claude Opus 5.5 (Anthropic) · para Leonardo Aguayo Lemus · 4NV40 Administración de Bases de Datos, UPIICSA-IPN"
date: "28 de octubre de 2026 · Documento escolar E-06"
toc: true
---

# 1. Qué hay y para qué

**Los archivos.** Están en `escolar/demo/`:

| Archivo | Qué hace |
|---|---|
| `consultas_demo_altas.sql` | Las 11 instrucciones de la demostración, numeradas del 0 al 10 |
| `deshacer_demo_altas.sql` | Borra lo que dieron de alta, para repetir la demostración |
| `.idea/` | El proyecto de DataGrip, con las dos conexiones ya hechas |

**La historia que cuentan.** Teocintle abre una sucursal en Atlixco (1), crea el puesto de
repostero (2) y contrata a Martín Salazar Rojas (3) con todo lo que la ley pide: su contrato
(4), su salario en el historial (5) y la forma de pago que él eligió (6). Luego se le
registran 2 horas extra (7), se comprueba todo junto (8) y se mira la bitácora que lo
registró sola (9). Al final, dos altas que **deben fallar** (10).

**Por qué ningún id va escrito a mano.** Los genera la base (`GENERATED ALWAYS AS
IDENTITY`). Cada alta busca lo que necesita por su llave natural: el área por su clave
(`SAT`), el puesto por su nombre, el trabajador por su número (`T0042`). Es lo que una
persona sí sabe, y así el script funciona en cualquier copia de la base.

**Probado.** Antes de la demostración el script se corrió completo con `psql` dentro de una
transacción que se deshizo al final: las altas 1 a 7 entran, la 8 y la 9 devuelven sus
renglones y las dos del punto 10 fallan con el error esperado.

# 2. Abrir DataGrip con la conexión lista

**Paso 1. PostgreSQL encendido.** No arranca solo en la mini PC:

```
pg_ctl -D "$env:PGDATA" start
```

**Paso 2. Abrir el proyecto.** En DataGrip, *Open* y la carpeta `escolar\demo`. La primera
vez pregunta si se confía en el proyecto: *Trust Project*. **Desmarcar** la casilla de
agregar carpetas a las exclusiones de Microsoft Defender; no hace falta y cambia la seguridad
del equipo.

En *Database Explorer* aparecen dos conexiones ya configuradas: `nomina · PostgreSQL` y
`nomina_acceso · PostgreSQL`, las dos a `localhost:5432` con el usuario `postgres` y sin
contraseña (la mini PC acepta conexiones locales en modo `trust`).

**Paso 3. Ligar el archivo a la base.** Arriba a la derecha del editor dice `<data
source>`: hay que elegir `nomina · PostgreSQL`. Sin esto DataGrip marca todo en rojo,
porque no sabe contra qué tablas revisar.

![Elegir la base para el archivo](demo/capturas/datagrip_01_elegir_base.png){width=100%}

**Tx: Auto** (en la barra) significa *autocommit*: cada instrucción se guarda en cuanto
termina. Para probar sin guardar se cambia a *Manual* y al final se pulsa *Rollback*.

# 3. Ejecutar, instrucción por instrucción

**Cómo se ejecuta una.** Se pone el cursor dentro de la instrucción y se pulsa
**Ctrl+Enter** (o el triángulo verde de la barra). DataGrip abre una lista *Statements* con
la instrucción bajo el cursor arriba: se elige esa. La palomita verde en el margen confirma
que corrió, y el resultado sale abajo, en *Services*.

![Elegir la instrucción a ejecutar](demo/capturas/datagrip_02_elegir_instruccion.png){width=100%}

**Instrucción 0: quién hace los cambios y en qué hora.** `SET raya.id_usuario = '3'` le dice
a los triggers de auditoría que quien trabaja es Recursos Humanos. `SET TIME ZONE
'America/Mexico_City'` corrige algo que se descubrió en la demostración: DataGrip abre la
sesión en UTC (la zona de Java) y la fecha de la bitácora no guarda zona, así que sin esta
línea las altas quedaban seis horas "en el futuro" junto a las de la aplicación.

**Instrucción 1: el área.** `RETURNING *` hace que el `INSERT` devuelva el renglón que
creó, con el `id_area` que le asignó la base:

![Alta del área](demo/capturas/datagrip_03_alta_area.png){width=100%}

**Instrucciones 2 y 3: el puesto y el empleado.** El empleado toma su área, puesto y turno
con subconsultas por nombre:

![Alta del empleado](demo/capturas/datagrip_04_alta_empleado.png){width=100%}

**Instrucciones 4 a 7: contrato, salario, forma de pago e incidencia.** Cada una busca al
trabajador por `numero_empleado = 'T0042'`. El SDI (salario diario integrado) se calcula en
la misma instrucción: `round(380.00 * 1.0647, 2)` = 404.59. La incidencia entra como
`CAPTURADA`: otra persona tendrá que aprobarla.

**Instrucción 8: comprobar.** Un solo `SELECT` con seis `JOIN` reúne lo que dieron de alta
las siete anteriores:

![Todo lo dado de alta, junto](demo/capturas/datagrip_05_comprobar.png){width=100%}

**Instrucción 9: la bitácora.** Nadie escribió en ella: la llenaron los triggers. Se ve
la tabla, el renglón, la acción, el usuario de la aplicación (3) y el de la base
(`postgres`, porque fue desde DataGrip; desde Raya dice `raya_app`). Con el `SET TIME ZONE`
la hora es la de México (15:42). El renglón 5 dice **BAJA**: es el borrado que hizo
`deshacer_demo_altas.sql` antes de repetir la demostración. La bitácora también anota lo que
se borra, con el renglón completo como estaba.

![La bitácora de auditoría](demo/capturas/datagrip_06_bitacora.png){width=100%}

# 4. Lo que la base no deja hacer

**10a. RFC repetido.** Un segundo trabajador con el RFC de Martín viola `UNIQUE (rfc)`.
El error lo da PostgreSQL, no la aplicación: aunque alguien se saltara Raya y entrara
directo a la base, el dato no pasa.

![El RFC repetido se rechaza](demo/capturas/datagrip_07_rechazo_rfc.png){width=100%}

**10b. Salario en cero.** Un contrato con `salario_diario = 0` viola
`CHECK (salario_diario > 0)`.

Que estas reglas vivan en la base y no solo en las pantallas es una de las ideas centrales
de la materia: la base es la última línea de defensa de los datos.

# 5. Repetir la demostración

Lo dado de alta en DataGrip queda guardado (Tx: Auto) y se ve también en Raya: Martín
aparece en *Empleados*, en la Sucursal Atlixco. Para volver a empezar se
abre `deshacer_demo_altas.sql`, se selecciona todo (**Ctrl+A**) y se ejecuta
(**Ctrl+Enter**). Borra en orden inverso, primero lo que depende y al final el área; al
revés, las llaves foráneas lo impedirían.
