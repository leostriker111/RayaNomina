---
title: Raya 3.0
subtitle: Correcciones al modelo de datos y sistema simplificado
author: Equipo Raya · 4NV40 Administración de Bases de Datos · UPIICSA-IPN
date: diciembre de 2026
lang: es-MX
---

# Resumen

**Raya 3.0 atiende las observaciones del profesor sobre la versión 2.0.** El modelo pasa de 11 a 17 tablas porque ahora modela cosas que antes estaban forzadas: el historial de puestos, las prestaciones, los roles y permisos, y las entidades débiles. La aplicación, en cambio, se hizo **más chica**: un CRUD de dos tablas con filtros y la función de la nómina, con pantallas hechas en un diseñador que genera el código.

La versión 2.0 (con entrada de usuarios, recibos PDF, timbrado y todo lo demás) se queda tal cual como **versión plus**, en la etiqueta `v2.0.0` del repositorio.

| Observación | Qué se hizo | Dónde verlo |
|---|---|---|
| Atributos compuestos: nombre (con varios nombres y apellidos), domicilio, fechas | `nombre` = nombres + primer_apellido + segundo_apellido (opcional); `domicilio` en 7 partes; la fecha se queda como DATE | `bd/02_tablas.sql`, sección 2.1 |
| Relación directa área–puesto, con verbos en ambos sentidos | `puesto.id_area` (un área agrupa muchos puestos); el puesto de cada empleado es un **historial** con fecha de inicio y de fin (`ocupacion`) | secciones 2.2 y 2.7 |
| Separar el acceso del modelo; usuarios y permisos menos forzados | Esquema aparte `seguridad`: rol, permiso, rol_permiso, usuario y bitácora. Su único puente con la nómina es `usuario.id_empleado` | sección 2.6 |
| La incidencia es entidad débil del empleado | Llave primaria (id_empleado, fecha, tipo): no existe sin su empleado y se repite con otro empleado | sección 2.3 |
| "Recibo" cambia a "pago" | `recibo` → `pago` y `desglose` → `detalle_pago` (cada renglón del pago) | sección 2.4 |
| Bitácora relacionada con usuarios | `bitacora.id_usuario` es llave foránea a `usuario`: se sabe quién hizo cada cambio | sección 2.6 |
| Entidad de prestaciones | `prestacion` y `puesto_prestacion`: cada puesto otorga las suyas | sección 2.5 |
| App simple: CRUD de 2 tablas con filtros y la nómina, código hecho con herramienta | Pygubu Designer (Tkinter) genera `rayaui.py`; la lógica va en `raya.py` | capítulo 4 |
| SQL: al menos 2 tablas, descripción, consulta y resultado | 9 consultas, todas de varias tablas | capítulo 3, `bd/06_consultas.sql` |
| Un archivo que reconstruya la base y que guarde lo que hace la app | `05_datos_demo.sql` (INSERTs) + `cambios_app.sql` (la app agrega cada cambio) + botón de respaldo | capítulo 5 |

# El modelo de datos

## 2.1 Atributos compuestos

**Un atributo compuesto es uno que se divide en partes con significado propio.** En la 2.0 el nombre estaba en dos columnas (`nombre`, `apellidos`), así que "María de la Luz Guadalupe Hernández Pérez" no se podía ordenar por apellido, y alguien con un solo apellido quedaba con un hueco raro.

| Compuesto | Partes (columnas) | Reglas |
|---|---|---|
| **nombre** | `nombres` (uno o varios, VARCHAR 100), `primer_apellido`, `segundo_apellido` | El segundo apellido es **opcional** (NULL). Ninguna parte acepta números ni espacios en las orillas |
| **domicilio** | `calle`, `numero_exterior`, `numero_interior` (opcional), `colonia`, `codigo_postal` (5 dígitos), `municipio`, `entidad` | Así se puede filtrar por municipio o código postal |
| **fecha** | *no se parte* | El tipo DATE ya trae día, mes y año, y valida que no exista el 31 de febrero. Se saca la parte que haga falta con `EXTRACT(month FROM fecha)` o `age()` (consulta 7) |

**En brModelo** el compuesto se dibuja como un atributo pegado a la entidad, y de él (no de la entidad) cuelgan sus partes; el inspector lo marca solo como *Compuesto: Sí*. Al convertir a lógico, brModelo pregunta si lo manda a otra tabla o a columnas de la misma: se eligen **columnas**. Nuestra edición de brModelo además le pone NOT NULL a las partes que no son opcionales y respeta su orden.

## 2.2 Área, puesto y el historial de puestos

**Un área agrupa muchos puestos; cada puesto pertenece a una sola área.** Antes el área se sabía solo pasando por el empleado (`empleado.id_area`), y un puesto podía quedar "en dos áreas" por error. Ahora la relación es directa: `puesto.id_area`.

**Un puesto lo desempeñan muchos empleados a lo largo del tiempo**, con fecha de inicio y de fin. Eso es la tabla `ocupacion`: un renglón por cada puesto que tuvo un empleado. El puesto de hoy es el renglón sin fecha de fin (un índice único parcial impide que haya dos abiertos). Así se contesta "¿qué puesto tenía en tal semana?", y la nómina de una semana pasada toma el puesto de esa semana (consulta 4).

Cada relación tiene su verbo **en los dos sentidos**, guardado en la base como comentario de la llave foránea (`COMMENT ON CONSTRAINT`):

| Padre | → verbo → | Hija | ← verbo ← |
|---|---|---|---|
| empleado | tiene | descuento | se descuenta a |
| concepto | clasifica | detalle_pago | es de tipo |
| pago | se detalla en | detalle_pago | forma parte de |
| empleado | es jefe de | empleado | reporta a |
| empleado | presenta | incidencia | depende de |
| empleado | ha ocupado | ocupacion | es de |
| puesto | es ocupado en | ocupacion | corresponde a |
| empleado | recibe | pago | es para |
| periodo | incluye | pago | corresponde a |
| concepto | clasifica | prestacion | se paga como |
| area | agrupa | puesto | pertenece a |
| prestacion | es otorgada por | puesto_prestacion | otorga |
| puesto | otorga | puesto_prestacion | es otorgada por |
| usuario | genera | bitacora | fue hecho por |
| permiso | es concedido por | rol_permiso | concede |
| rol | concede | rol_permiso | es concedido por |
| empleado | accede como | usuario | es |
| rol | se asigna a | usuario | tiene |

## 2.3 Entidades débiles: incidencia y ocupación

**Una entidad débil no tiene identificador propio: se identifica por su dueño más una llave parcial.** La incidencia no existe sin el empleado al que le pasó: "el empleado da las incidencias; las incidencias dependen del empleado". Por eso su llave primaria es **(id_empleado, fecha, tipo)**: el mismo día y el mismo tipo se pueden repetir, pero con otro empleado. Ya no tiene `id_incidencia`.

| Entidad débil | Dueño | Llave parcial | Llave primaria |
|---|---|---|---|
| `incidencia` | empleado | fecha, tipo | (id_empleado, fecha, tipo) |
| `ocupacion` | empleado | fecha_inicio | (id_empleado, fecha_inicio) |

**En brModelo** la línea entre la relación y la entidad débil se marca como *Entidad débil* en el inspector (se dibuja doble) y la llave parcial son sus atributos identificadores. El brModelo original no hacía nada distinto al convertir; **le agregamos** que, si la línea es doble, la llave foránea del dueño entre también en la llave primaria (`conversorConceitualParaLogico.java`, método `esLineaDebil`). El modelo conceptual de la sección 2.7 se convierte solo y da exactamente esas llaves.

## 2.4 Pago, detalle del pago y concepto

**El empleado no "cobra un recibo": recibe un pago.** El recibo es solo el papel que lo comprueba y se imprime a partir del pago. Por eso la tabla se llama `pago` (uno por empleado por semana) y sus renglones `detalle_pago`.

- **Concepto**: el catálogo de *tipos* de renglón que puede llevar un pago, cada uno con su clave del SAT: sueldo, horas extra, vales, ISR, IMSS, préstamo… Son 12 y no cambian con el uso.
- **Detalle del pago**: *este* concepto en *este* pago, con su importe, la parte exenta y la **explicación** de la cuenta ("450.00 diarios × 7 días = 3150.00"). Es una entidad asociativa entre pago y concepto: un pago tiene varios conceptos y un concepto aparece en muchos pagos (consulta 5).

## 2.5 Prestaciones

**Una prestación es lo que la empresa da además del sueldo** (vales de despensa, premio de asistencia, premio de puntualidad). Se calcula como monto fijo o como porcentaje del sueldo, y algunas se pierden con una falta. Cada puesto otorga las suyas (`puesto_prestacion`, muchos a muchos) y cada prestación sale en el pago con su concepto. Agregó dos tablas y ninguna regla rara: el cálculo solo recorre las prestaciones del puesto (consulta 3).

## 2.6 Seguridad aparte: usuarios, roles, permisos y bitácora

**Quién entra al sistema y qué puede hacer no es parte de la nómina**, así que vive en su propio esquema, `seguridad`. En la 2.0 el rol era un texto en el usuario y los permisos un diccionario en el código; ahora es el modelo de roles de siempre:

- `rol` (Dirección, RH, Nóminas, Supervisor) y `permiso` (ver empleados, editar puestos, generar la nómina…), unidos por `rol_permiso`.
- `usuario` tiene un rol. Su único puente con la nómina es `id_empleado`, opcional y único: un usuario *puede* ser también trabajador (el supervisor), pero el de Dirección no.
- `bitacora` ahora es hija de `usuario`: cada cambio dice **quién** lo hizo (consulta en la app), qué tabla, qué llave, y el registro antes y después en JSON. La llenan triggers, así que no se puede saltar. Si alguien entra directo a la base, queda el usuario de la base de datos.

La app se conecta con un usuario de base (`raya_app`) que **no puede leer** las contraseñas ni borrar en la bitácora.

## 2.7 Diagramas

**Diagrama entidad-relación completo** (todas las tablas, en pata de gallo). Lo dibuja `modelo/diagramas.py` leyendo la base, así que no se queda atrás del esquema.

![Diagrama E-R completo](../modelo/raya3_er_completo.svg){width=100%}

**Diagrama entidad-relación simplificado** (solo llaves, para ver las relaciones de un vistazo).

![Diagrama E-R simplificado](../modelo/raya3_er_simplificado.svg){width=100%}

**Modelo conceptual en brModelo** (notación de Heuser): atributos compuestos con sus partes colgando, líneas dobles en las entidades débiles y cada rombo con sus dos verbos. Lo genera `modelo/generar_conceptual.py`; brModelo lo convierte a lógico y saca el SQL (`modelo/raya3_postgresql.sql`).

![Modelo conceptual en brModelo](../modelo/raya3_conceptual.png){width=100%}

## 2.8 Las 17 tablas

| Tabla | Esquema | Qué guarda | Llave primaria |
|---|---|---|---|
| area | public | Departamentos: producción, mostrador, reparto, administración | id_area |
| puesto | public | Puestos con su tabulador (salario mínimo y máximo) y su área | id_puesto |
| prestacion | public | Lo que se da además del sueldo, fijo o en porcentaje | id_prestacion |
| puesto_prestacion | public | Qué prestaciones otorga cada puesto | (id_puesto, id_prestacion) |
| empleado | public | Trabajadores, con nombre y domicilio compuestos; nunca se borran | id_empleado |
| ocupacion | public | **Débil.** Historial de puestos con fecha de inicio y fin | (id_empleado, fecha_inicio) |
| incidencia | public | **Débil.** Faltas, incapacidades y horas extra por día | (id_empleado, fecha, tipo) |
| descuento | public | INFONAVIT, FONACOT o préstamo: cuánto por semana y entre qué fechas | id_descuento |
| periodo | public | Cada semana de nómina: calculada o pagada | id_periodo |
| pago | public | Lo que recibe un empleado en una semana (antes "recibo") | id_pago |
| detalle_pago | public | Cada renglón del pago: concepto, importe y explicación | (id_pago, clave_concepto) |
| concepto | public | Catálogo de percepciones y deducciones con clave del SAT | clave |
| rol | seguridad | Grupos de permisos | id_rol |
| permiso | seguridad | Acciones que se pueden permitir | clave |
| rol_permiso | seguridad | Qué permisos concede cada rol | (id_rol, clave_permiso) |
| usuario | seguridad | Quién entra, con su rol y, si aplica, su empleado | id_usuario |
| bitacora | seguridad | Quién cambió qué y cuándo, con el antes y el después | id_bitacora |

Las reglas de negocio que la base cuida sola (no se contrata a menores de 15 años, la transferencia necesita CLABE, el neto nunca es negativo, una semana pagada ya no se toca, etc.) están junto a cada columna en `bd/02_tablas.sql` y `bd/03_reglas_y_permisos.sql`, cada una con la ley o la razón que la pide.

# Consultas

Las 9 consultas están en `bd/06_consultas.sql`. Cada una usa al menos dos tablas; el resultado se tomó de la base con la empresa de demostración (40 empleados, semana 49 de 2026 pagada).

## 1. Plantilla actual: cada empleado con su área y su puesto de hoy

**Descripción.** Une empleado con su historial de puestos (ocupacion) y de ahí con puesto y área. El puesto de HOY es el renglón del historial que no tiene fecha de fin. El nombre se arma con sus tres partes (atributo compuesto); concat_ws salta el segundo apellido si no hay.

```sql
SELECT e.numero_empleado,
       concat_ws(' ', e.nombres, e.primer_apellido, e.segundo_apellido) AS nombre,
       a.nombre AS area, p.nombre AS puesto, e.salario_diario
  FROM empleado e
  JOIN ocupacion o ON o.id_empleado = e.id_empleado AND o.fecha_fin IS NULL
  JOIN puesto p    ON p.id_puesto = o.id_puesto
  JOIN area a      ON a.id_area = p.id_area
 WHERE e.estatus = 'ACTIVO'
 ORDER BY a.nombre, p.nombre, e.numero_empleado
 LIMIT 10;
```

**Resultado** (10 filas):

| numero empleado | nombre | area | puesto | salario diario |
|---|---|---|---|---|
| E0002 | Guadalupe Reyes Gómez | Administración | Auxiliar administrativo | 480.00 |
| E0003 | Juan García Reyes | Administración | Auxiliar administrativo | 480.00 |
| E0001 | José Sánchez Ramírez | Administración | Gerente | 1,200.00 |
| E0031 | Pedro Díaz Gutiérrez | Mostrador | Cajero | 390.00 |
| E0032 | Patricia González García | Mostrador | Cajero | 390.00 |
| E0033 | Francisco Gómez González | Mostrador | Cajero | 390.00 |
| E0034 | Leticia Gutiérrez Sánchez | Mostrador | Cajero | 390.00 |
| E0023 | Juan García Reyes | Mostrador | Vendedor de mostrador | 360.00 |
| E0024 | Rosa Ramírez Díaz | Mostrador | Vendedor de mostrador | 360.00 |
| E0025 | Luis Jiménez Hernández | Mostrador | Vendedor de mostrador | 360.00 |

## 2. Historial de puestos: quién ha cambiado de puesto y cuándo

**Descripción.** La entidad débil OCUPACION guarda cada puesto que tuvo un empleado con su fecha de inicio y de fin. Se listan solo los empleados con más de un renglón en su historial.

```sql
SELECT e.numero_empleado, e.nombres || ' ' || e.primer_apellido AS empleado,
       p.nombre AS puesto, o.fecha_inicio, coalesce(o.fecha_fin::text, 'hoy') AS hasta
  FROM ocupacion o
  JOIN empleado e ON e.id_empleado = o.id_empleado
  JOIN puesto p   ON p.id_puesto = o.id_puesto
 WHERE o.id_empleado IN (SELECT id_empleado FROM ocupacion GROUP BY id_empleado HAVING count(*) > 1)
 ORDER BY e.numero_empleado, o.fecha_inicio;
```

**Resultado** (4 filas):

| numero empleado | empleado | puesto | fecha inicio | hasta |
|---|---|---|---|---|
| E0002 | Guadalupe Reyes | Ayudante de horno | 2020-11-03 | 2023-05-31 |
| E0002 | Guadalupe Reyes | Auxiliar administrativo | 2023-06-01 | hoy |
| E0009 | Jorge López | Vendedor de mostrador | 2019-10-10 | 2024-03-03 |
| E0009 | Jorge López | Panadero | 2024-03-04 | hoy |

## 3. Puestos por área: cuántos lo ocupan y qué prestaciones otorga

**Descripción.** Relación directa área–puesto (1 a muchos) sin pasar por el empleado, y la relación muchos a muchos puesto–prestación por medio de puesto_prestacion.

```sql
SELECT a.nombre AS area, p.nombre AS puesto, p.salario_minimo, p.salario_maximo,
       (SELECT count(*) FROM ocupacion o WHERE o.id_puesto = p.id_puesto AND o.fecha_fin IS NULL) AS empleados,
       string_agg(pr.nombre, ', ' ORDER BY pr.nombre) AS prestaciones
  FROM area a
  JOIN puesto p ON p.id_area = a.id_area
  LEFT JOIN puesto_prestacion pp ON pp.id_puesto = p.id_puesto
  LEFT JOIN prestacion pr        ON pr.id_prestacion = pp.id_prestacion
 GROUP BY a.nombre, p.id_puesto
 ORDER BY a.nombre, p.nombre;
```

**Resultado** (8 filas):

| area | puesto | salario minimo | salario maximo | empleados | prestaciones |
|---|---|---|---|---|---|
| Administración | Auxiliar administrativo | 420.00 | 600.00 | 2 | Vales de despensa |
| Administración | Gerente | 900.00 | 1,400.00 | 1 | Vales de despensa |
| Mostrador | Cajero | 340.00 | 450.00 | 4 | Premio de asistencia, Vales de despensa |
| Mostrador | Vendedor de mostrador | 315.04 | 420.00 | 8 | Premio de asistencia, Vales de despensa |
| Producción | Ayudante de horno | 315.04 | 400.00 | 6 | Premio de asistencia, Premio de puntualidad, Vales de despensa |
| Producción | Maestro panadero | 520.00 | 700.00 | 3 | Premio de asistencia, Premio de puntualidad, Vales de despensa |
| Producción | Panadero | 380.00 | 520.00 | 10 | Premio de asistencia, Premio de puntualidad, Vales de despensa |
| Reparto | Repartidor | 350.00 | 460.00 | 6 | Premio de asistencia, Vales de despensa |

## 4. Nómina de la semana 49 por área

**Descripción.** Suma lo que se pagó en la semana 49 de 2026 agrupado por área. El área sale del puesto que el empleado tenía EN ESA SEMANA (no el de hoy), gracias al historial.

```sql
SELECT a.nombre AS area, count(*) AS pagos,
       sum(g.total_percepciones) AS percepciones, sum(g.total_deducciones) AS deducciones,
       sum(g.neto) AS neto
  FROM pago g
  JOIN periodo pe  ON pe.id_periodo = g.id_periodo
  JOIN ocupacion o ON o.id_empleado = g.id_empleado
                  AND o.fecha_inicio <= pe.fecha_fin AND (o.fecha_fin IS NULL OR o.fecha_fin >= pe.fecha_inicio)
  JOIN puesto p    ON p.id_puesto = o.id_puesto
  JOIN area a      ON a.id_area = p.id_area
 WHERE pe.anio = 2026 AND pe.numero = 49
 GROUP BY a.nombre
 ORDER BY neto DESC;
```

**Resultado** (4 filas):

| area | pagos | percepciones | deducciones | neto |
|---|---|---|---|---|
| Producción | 19 | 70,068.43 | 9,561.43 | 60,507.00 |
| Mostrador | 12 | 35,988.00 | 3,774.50 | 32,213.50 |
| Reparto | 6 | 19,380.00 | 2,313.32 | 17,066.68 |
| Administración | 3 | 15,570.00 | 2,480.15 | 13,089.85 |

## 5. El pago de un empleado, renglón por renglón

**Descripción.** El PAGO (antes "recibo") de E0010 en la semana 49 con su DETALLE: cada concepto con su importe y la explicación de la cuenta que lo produjo.

```sql
SELECT c.tipo, c.nombre AS concepto, d.importe, d.explicacion
  FROM detalle_pago d
  JOIN concepto c ON c.clave = d.clave_concepto
  JOIN pago g     ON g.id_pago = d.id_pago
  JOIN periodo pe ON pe.id_periodo = g.id_periodo
  JOIN empleado e ON e.id_empleado = g.id_empleado
 WHERE e.numero_empleado = 'E0010' AND pe.anio = 2026 AND pe.numero = 49
 ORDER BY c.tipo DESC, d.importe DESC;
```

**Resultado** (9 filas):

| tipo | concepto | importe | explicacion |
|---|---|---|---|
| PERCEPCION | Sueldo | 3,150.00 | 450.00 diarios × 7.0000 días = 3150.00 |
| PERCEPCION | Horas extra dobles | 1,012.50 | 9 h × (450.00 / 8) × 2 = 1012.50; exento 506.25 |
| PERCEPCION | Horas extra triples | 337.50 | 2.00 h × (450.00 / 8) × 3 = 337.50; pasan de 9: gravadas |
| PERCEPCION | Premio de puntualidad | 315.00 | Premio de puntualidad: 10.00 % del sueldo (3150.00) = 315.00 |
| PERCEPCION | Premio de asistencia | 315.00 | Premio de asistencia: 10.00 % del sueldo (3150.00) = 315.00 |
| PERCEPCION | Vales de despensa | 150.00 | Vales de despensa: monto fijo de 150.00 a la semana |
| DEDUCCION | ISR retenido | 584.86 | gravado 4773.75: 427.56 + (4773.75 - 4037.35) × 21.36 % = 584.86; menos subsidio 0 = 584.86 |
| DEDUCCION | Cuotas IMSS del trabajador | 82.47 | SBC 475.27 × 2.375 % + excedente 123.34 × 0.40 % × 7.0000 días = 82.47 |
| DEDUCCION | Cuota sindical | 31.50 | 1 % del sueldo 3150.00 = 31.50 |

## 6. Incidencias capturadas por empleado y semana

**Descripción.** La entidad débil INCIDENCIA (una por empleado, día y tipo) resumida por semana ISO con FILTER: cuántas faltas, días de incapacidad y horas extra tuvo cada quien.

```sql
SELECT e.numero_empleado, extract(week FROM i.fecha)::int AS semana,
       count(*) FILTER (WHERE i.tipo = 'FALTA') AS faltas,
       count(*) FILTER (WHERE i.tipo = 'INCAPACIDAD') AS incapacidades,
       coalesce(sum(i.cantidad) FILTER (WHERE i.tipo = 'HORAS_EXTRA'), 0) AS horas_extra
  FROM incidencia i
  JOIN empleado e ON e.id_empleado = i.id_empleado
 GROUP BY e.numero_empleado, semana
 ORDER BY semana, e.numero_empleado;
```

**Resultado** (7 filas):

| numero empleado | semana | faltas | incapacidades | horas extra |
|---|---|---|---|---|
| E0010 | 49 | 0 | 0 | 11.00 |
| E0012 | 49 | 1 | 0 | 0 |
| E0015 | 49 | 0 | 2 | 0 |
| E0018 | 49 | 0 | 0 | 2.00 |
| E0021 | 49 | 2 | 0 | 0 |
| E0005 | 50 | 0 | 0 | 2.00 |
| E0012 | 50 | 1 | 0 | 0 |

## 7. Atributos compuestos: nombres largos, un solo apellido y cumpleaños del mes

**Descripción.** Como el nombre está en partes, se puede preguntar por cada parte; y de la fecha (que no se parte en columnas) se saca el mes y la edad con EXTRACT y age().

```sql
SELECT e.numero_empleado, e.nombres, e.primer_apellido,
       coalesce(e.segundo_apellido, '(sin segundo apellido)') AS segundo_apellido,
       e.municipio || ', ' || e.entidad AS vive_en,
       extract(year FROM age(DATE '2026-12-11', e.fecha_nacimiento))::int AS edad
  FROM empleado e
 WHERE e.segundo_apellido IS NULL
    OR array_length(string_to_array(e.nombres, ' '), 1) > 2
    OR extract(month FROM e.fecha_nacimiento) = 12
 ORDER BY e.numero_empleado;
```

**Resultado** (5 filas):

| numero empleado | nombres | primer apellido | segundo apellido | vive en | edad |
|---|---|---|---|---|---|
| E0011 | Pedro | Díaz | Gutiérrez | San Pedro Cholula, Puebla | 40 |
| E0023 | Juan | García | Reyes | Puebla, Puebla | 27 |
| E0035 | Ricardo | Pérez | Flores | Puebla, Puebla | 40 |
| E0039 | Fernando | Vázquez | (sin segundo apellido) | Puebla, Puebla | 37 |
| E0040 | María de la Luz Guadalupe | Hernández | Pérez | Puebla, Puebla | 36 |

## 8. Usuarios del sistema: su rol, sus permisos y si también son empleados

**Descripción.** El esquema seguridad aparte de la nómina. rol y permiso se unen por rol_permiso (muchos a muchos); usuario se liga a empleado solo si también trabaja ahí.

```sql
SELECT u.correo, r.nombre AS rol,
       string_agg(rp.clave_permiso, ', ' ORDER BY rp.clave_permiso) AS permisos,
       coalesce(e.numero_empleado, '—') AS es_empleado
  FROM seguridad.usuario u
  JOIN seguridad.rol r              ON r.id_rol = u.id_rol
  JOIN seguridad.rol_permiso rp     ON rp.id_rol = r.id_rol
  LEFT JOIN empleado e              ON e.id_empleado = u.id_empleado
 GROUP BY u.id_usuario, r.nombre, e.numero_empleado
 ORDER BY u.id_usuario;
```

**Resultado** (4 filas):

| correo | rol | permisos | es empleado |
|---|---|---|---|
| direccion@teocintle.example | DIRECCION | BITACORA_VER, EMPLEADOS_VER, NOMINA_PAGAR | — |
| rh@teocintle.example | RH | EMPLEADOS_EDITAR, EMPLEADOS_VER, INCIDENCIAS_CAPTURAR, PUESTOS_EDITAR | — |
| nominas@teocintle.example | NOMINAS | EMPLEADOS_VER, NOMINA_GENERAR | — |
| supervisor@teocintle.example | SUPERVISOR | EMPLEADOS_VER, INCIDENCIAS_CAPTURAR | E0004 |

## 9. Empleados que ganan fuera del tabulador de su puesto

**Descripción.** Compara el salario diario de cada empleado activo contra el mínimo y el máximo de su puesto actual. Sirve a RH para revisar sueldos (si sale vacía, todos están bien).

```sql
SELECT e.numero_empleado, p.nombre AS puesto, e.salario_diario, p.salario_minimo, p.salario_maximo
  FROM empleado e
  JOIN ocupacion o ON o.id_empleado = e.id_empleado AND o.fecha_fin IS NULL
  JOIN puesto p    ON p.id_puesto = o.id_puesto
 WHERE e.estatus = 'ACTIVO'
   AND (e.salario_diario < p.salario_minimo OR e.salario_diario > p.salario_maximo)
 ORDER BY e.numero_empleado;
```

**Resultado** (0 filas):

*La consulta no regresó filas: nadie gana fuera del tabulador de su puesto.*



# El sistema

## 4.1 Qué hace

**La 3.0 hace tres cosas, y nada más**, en una sola ventana con tres pestañas:

1. **Empleados** (tabla 1 del CRUD): buscar por nombre o número y filtrar por área, puesto y estatus; alta, cambio y baja. Al cambiar de puesto no se sobrescribe: se cierra el renglón del historial y se abre uno nuevo. La baja es lógica: el empleado nunca se borra.
2. **Puestos** (tabla 2 del CRUD): filtrar por nombre y área; alta y cambio con su tabulador y las prestaciones que otorga.
3. **Nómina**: elegir la semana, **generar** los pagos de todos los empleados (con la explicación de cada renglón), revisarlos, sacar los **recibos en PDF** (el del empleado elegido o los de toda la semana, una hoja cada uno) y marcarla como pagada. Una semana pagada ya no se puede recalcular.

No hay pantalla de entrada ni manejo de usuarios: la app trabaja a nombre del usuario de RH y la bitácora lo registra.

## 4.2 Pantallas hechas con un diseñador

**Las pantallas no se programaron a mano: se dibujaron en Pygubu Designer**, un diseñador visual para Tkinter (la biblioteca de ventanas que ya trae Python). El diseño se guarda en `app/raya.ui` y el diseñador genera el código:

| Archivo | Quién lo escribe | Qué tiene |
|---|---|---|
| `raya.ui` | Pygubu Designer | El diseño: cada caja, botón, tabla y a qué función llama |
| `rayaui.py` | Pygubu Designer (botón *Generar código*) | La clase `RayaUI` con los widgets. Se vuelve a generar cada vez: no se edita |
| `raya.py` | Nosotros | Hereda de `RayaUI` y llena las funciones de los botones (`on_guardar_empleado`, `on_generar_nomina`…) |
| `datos.py` | Nosotros | Todo el SQL a la vista: cada INSERT, UPDATE y SELECT escrito completo |
| `nomina.py` | Nosotros | El cálculo del pago, sin base ni pantalla: recibe números y regresa números |
| `recibo_pdf.py` | Nosotros | El recibo en PDF (reportlab): solo dibuja lo que ya leyó `datos.py` |

Si se mueve un botón en el diseñador, se regenera `rayaui.py` y la lógica no se toca. Sin el diseñador abierto, `python app/generar_pantallas.py` hace lo mismo que su botón.

![Empleados: filtros, lista y formulario con nombre y domicilio compuestos](capturas/01_empleados.png){width=100%}

![Empleados filtrados por el área de Producción](capturas/02_empleados_filtro_produccion.png){width=100%}

![Puestos: área, tabulador y las prestaciones que otorga](capturas/03_puestos.png){width=100%}

![Nómina de la semana 49: cada pago y el detalle con su explicación](capturas/04_nomina_semana49.png){width=100%}

![El recibo PDF de un pago: percepciones, deducciones, neto y cómo se calculó cada renglón](capturas/05_recibo_pdf.png){width=85%}

# Reconstruir la base

**Si la base se borra, se vuelve a dejar igual con un comando.** Hay dos caminos y los dos se probaron automáticamente (la base se borra, se reconstruye y se compara tabla por tabla con una huella md5):

| Archivo | Qué es | Cómo se usa |
|---|---|---|
| `bd/01` a `bd/04` | La base vacía: tablas, reglas, permisos y catálogos | `crear_base.ps1` |
| `bd/05_datos_demo.sql` | La empresa de demostración en INSERTs | `crear_base.ps1 -Demo` |
| `bd/cambios_app.sql` | **Todo lo que se hace desde la app**, en orden. La app agrega cada operación como un bloque `BEGIN … COMMIT` con los valores ya puestos | `crear_base.ps1 -Demo -Cambios` |
| respaldo (botón *Respaldo .sql*) | Toda la información de la empresa como INSERTs, en el orden correcto | `crear_base.ps1 -Respaldo archivo.sql` |
| `bd/07_ajustar_secuencias.sql` | Deja los contadores de id después del último usado | lo corre `crear_base.ps1` solo |

Para que el archivo de cambios dé exactamente la misma base al volver a correrlo, la app pide el id a la secuencia **antes** de insertar y lo escribe en el INSERT. Si lo pusiera la base, un alta que falló gastaría un número y las llaves foráneas quedarían corridas.

# Pruebas

`pruebas/test_raya3.py` tiene 25 pruebas automáticas y todas pasan (`python -m pytest raya3/pruebas`):

- **Cálculo** (sin base): semana completa, una falta (7 − 7/6 = 5.8333 días), horas extra dobles y triples, prestación que se pierde con una falta, cuota sindical, descuento que no deja el neto negativo.
- **Reglas de la base**: la incidencia no se repite el mismo día y tipo (pero sí con otro empleado), un nombre con números no entra, un solo puesto abierto por empleado, una semana pagada no se toca, la app no puede leer contraseñas, la bitácora registra quién y qué cambió.
- **CRUD y nómina**: alta con su historial, filtros, cambio de puesto que guarda la historia, puestos con prestaciones, tabulador al revés rechazado, nómina de la semana 50 con un empleado que entró a media semana, recálculo sin duplicar, marcar pagada y baja.
- **Reconstrucción**: con el archivo de cambios y con el respaldo la base queda idéntica.
