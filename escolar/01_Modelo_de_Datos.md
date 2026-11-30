---
titulo: Modelo de datos de Raya 2.0
subtitulo: Por qué 11 tablas, cómo se relacionan y qué reglas cuida la base
autor: Equipo Raya · 4NV40 Administración de Bases de Datos · UPIICSA-IPN
fecha: diciembre de 2026
---

# La decisión

## De 37 tablas a 11

**La versión 1.0 tenía 37 tablas en dos bases de datos; la 2.0 tiene 11 en una sola (`raya`).** El sistema sigue haciendo lo esencial de una nómina semanal —empleados, incidencias, cálculo, autorización, pago y recibos— pero el modelo ahora se puede revisar a ojo.

La regla para decidir qué se queda en la base fue una sola:

- **Va en la base** lo que *cambia con el uso* y hay que *poder consultar o auditar después*: personas, semanas, incidencias, recibos y quién hizo qué.
- **Va en la aplicación** lo que *es fijo o se puede volver a calcular*: las tarifas que publica el gobierno cada año, los permisos de cada rol y los archivos (PDF, XML, archivo del banco), que se generan de nuevo a partir de los datos.

En el mundo real así se trabaja también: una tabla que nadie captura y que solo se lee no aporta nada que no aporte una constante bien documentada, y sí agrega uniones (JOIN) que revisar.

## Qué se fue de la base y adónde

| Antes (tablas de la 1.0) | Ahora | Por qué |
|---|---|---|
| parametro_anual, valor_uma, tarifa_isr, cuota_imss, cuota_cesantia, dia_festivo | `app/raya/parametros_2026.py` | Valores que publica el gobierno una vez al año; nadie los teclea |
| rol, permiso, rol_permiso | columna `usuario.rol` + un diccionario en `seguridad.py` | Son 5 roles fijos |
| intento_acceso, codigo_recuperacion | columnas en `usuario` | Basta saber los intentos fallidos y el código vigente |
| nomina_acceso (segunda base) | todo en `raya` | Entre dos bases no puede haber llaves foráneas: se perdía integridad |
| banco | se deduce de los 3 primeros dígitos de la CLABE | Solo se usaba para mostrar el nombre |
| archivo, documento, cfdi, correo, dispersion, certificado_csd | se generan al vuelo; queda `recibo.uuid_timbre` | Un PDF o un XML se vuelve a generar desde los datos |
| contrato, historial_salario | columnas en `empleado` + la bitácora | La bitácora ya guarda el salario anterior con fecha y responsable |
| prestacion, prestacion_puesto, prestacion_empleado | prestaciones de ley en el cálculo | Todos reciben las de ley |
| tipo_incidencia | CHECK en `incidencia.tipo` | Son 3 tipos que no cambian |
| turno, area_supervisor, empresa | fuera | Una empresa, jornada diurna de 8 horas |

## Cómo se revisó

**El modelo no lo revisó una sola persona.** La propuesta escrita (`bd/PROPUESTA_MODELO_V2.md`) se mandó a tres modelos de IA distintos (Claude Opus 4.6, Claude Sonnet 4.6 y Gemini 3.8) para que buscaran huecos de diseño y de ley. Cada observación se verificó antes de aceptarla.

| Observación | Decisión |
|---|---|
| Faltaba registrar qué descuento cobra cada renglón del recibo | Aceptada: `desglose.id_descuento` (y el saldo se calcula, no se guarda) |
| Se podían capturar dos incidencias del mismo tipo en la semana | Aceptada: `UNIQUE (id_empleado, id_periodo, tipo)` |
| Faltas + incapacidad podían sumar más de 7 días | Aceptada: trigger que lo impide |
| Las incidencias se podían cambiar con la semana ya calculada | Aceptada: solo se tocan con la semana abierta |
| La bitácora no sabía qué usuario de la app hizo el cambio | Aceptada: la app avisa con `set_config('raya.id_usuario', ...)` |
| La fecha de fin de semana debía cuadrar con la de inicio | Aceptada: `CHECK (fecha_fin = fecha_inicio + 6)` |
| Las horas extra después de la 9.ª no se pagaban | Aceptada: todas se pagan, las que pasan de 9 al triple (art. 68 LFT) |
| El subsidio al empleo "es una tabla" | Rechazada: desde mayo de 2024 es 15.02 % de la UMA (decreto DOF 31-12-2025) |
| La cuota fija del IMSS la paga el trabajador | Rechazada: la cuota fija la paga solo el patrón (art. 106-I LSS) |

> Las tres revisiones completas están en el historial del proyecto; aquí van las que cambiaron el diseño.

## Cómo se modeló: con la herramienta CASE

**El modelo se dibujó en brModelo (edición CASE), la herramienta de la materia, modificada para este proyecto.** El modelo conceptual (`case/raya_conceptual.xml`) se convierte al lógico con el comando nuevo *Convertir a lógico automáticamente*, que resuelve los conflictos de la conversión y anota cada decisión; después *Generar código → Script SQL (DDL) para… → PostgreSQL* produce el DDL (`case/generado/raya_postgresql.sql`).

Los conflictos que la conversión resolvió sola fueron:

- **Relación recursiva** *es jefe de*: una columna `id_jefe` en la misma tabla, no una tabla aparte.
- **Relación 1:1 opcional** *accede como*: la llave va en `usuario` (la entidad con menos relaciones).
- **Dos relaciones hacia la misma tabla** (*captura* y *revisa*, ambas a `usuario`): dos llaves foráneas separadas, `id_usuario_captura` e `id_usuario_revisa`. La versión original de brModelo las fundía en una sola; se corrigió.
- **Entidad asociativa** DESGLOSE: su llave primaria es (id_recibo, clave_concepto), sus llaves foráneas obligatorias.
- **Nada en cascada**: las llaves usan RESTRICT, porque en nómina el historial es evidencia legal.

El script de `bd/02_tablas.sql` es ese mismo DDL más lo que un diagrama no dibuja: reglas CHECK, valores por omisión, índices y comentarios. El mismo modelo generó también los scripts para los otros 20 manejadores de la lista de SAP PowerDesigner (SQL Server, Oracle, MySQL, MariaDB, SAP HANA, IBM Db2, Teradata, SQLite y demás, en `case/generado/`), y se ejecutaron en PostgreSQL, SQL Server, MariaDB y SQLite.

![El modelo conceptual en brModelo (notación de Heuser)](capturas/12_brmodelo_conceptual.png)

# Las entidades y sus relaciones

## Las 11 entidades en una frase

| Entidad | Qué guarda | Llave |
|---|---|---|
| AREA | Departamento de la panadería (producción, mostrador, reparto, administración) | id_area |
| PUESTO | Puesto con su tabulador: salario mínimo y máximo | id_puesto |
| EMPLEADO | Trabajador: datos fiscales, salario, forma de pago; nunca se borra, se da de baja | id_empleado |
| USUARIO | Quien entra al sistema, con su rol y el hash de su contraseña | id_usuario |
| PERIODO | Una semana de nómina (lunes a domingo) y su estado | id_periodo |
| INCIDENCIA | Falta, incapacidad u horas extra de un empleado en una semana | id_incidencia |
| DESCUENTO | INFONAVIT, FONACOT o préstamo: cuánto por semana y, si aplica, el total | id_descuento |
| RECIBO | Lo que se le paga a un empleado en una semana | id_recibo |
| CONCEPTO | Catálogo de renglones del recibo con su clave del SAT | clave |
| DESGLOSE | Cada renglón de un recibo: un concepto, su importe y la cuenta que lo explica | id_recibo + clave_concepto |
| BITACORA | Quién cambió qué y cuándo; la llenan los triggers | id_bitacora |

## Las relaciones en prosa

Cada relación se lee en los dos sentidos. El verbo está guardado en la propia base como comentario de la llave foránea (`COMMENT ON CONSTRAINT ... IS 'agrupa'`), y de ahí lo toman los diagramas.

- **Un área agrupa a** cero o muchos empleados; cada empleado pertenece a exactamente un área.
- **Un puesto es ocupado por** cero o muchos empleados; cada empleado ocupa exactamente un puesto.
- **Un empleado es jefe de** cero o muchos empleados; cada empleado tiene cero o un jefe (relación recursiva).
- **Un empleado accede como** cero o un usuario; un usuario corresponde a cero o un empleado (los de oficina pueden no estar en la nómina; un usuario EMPLEADO siempre lo está).
- **Un empleado presenta** cero o muchas incidencias; cada incidencia es de exactamente un empleado.
- **Un periodo registra** cero o muchas incidencias; cada incidencia ocurre en exactamente una semana.
- **Un usuario captura** cero o muchas incidencias; cada incidencia la capturó exactamente un usuario.
- **Un usuario revisa** cero o muchas incidencias; cada incidencia la revisa cero o un usuario, y nunca quien la capturó.
- **Un usuario autoriza** cero o muchas semanas; cada semana la autoriza cero o un usuario de Dirección.
- **Un empleado tiene** cero o muchos descuentos; cada descuento es de exactamente un empleado.
- **Un periodo incluye** cero o muchos recibos; cada recibo es de exactamente una semana.
- **Un empleado cobra** cero o muchos recibos; cada recibo es de exactamente un empleado.
- **Un recibo se desglosa en** uno o muchos renglones; cada renglón pertenece a exactamente un recibo.
- **Un concepto clasifica** cero o muchos renglones; cada renglón es de exactamente un concepto.
- **Un descuento se cobra en** cero o muchos renglones; cada renglón cobra cero o un descuento.

## Tabla de relaciones

| Padre | Verbo | Hijo | Cardinalidad | Cómo queda en tablas |
|---|---|---|---|---|
| area | agrupa | empleado | 1 : 0..N | empleado.id_area NOT NULL |
| puesto | es ocupado por | empleado | 1 : 0..N | empleado.id_puesto NOT NULL |
| empleado | es jefe de | empleado | 0..1 : 0..N | empleado.id_jefe (recursiva) |
| empleado | accede como | usuario | 0..1 : 0..1 | usuario.id_empleado UNIQUE |
| empleado | presenta | incidencia | 1 : 0..N | incidencia.id_empleado NOT NULL |
| periodo | registra | incidencia | 1 : 0..N | incidencia.id_periodo NOT NULL |
| usuario | captura | incidencia | 1 : 0..N | incidencia.id_usuario_captura NOT NULL |
| usuario | revisa | incidencia | 0..1 : 0..N | incidencia.id_usuario_revisa |
| usuario | autoriza | periodo | 0..1 : 0..N | periodo.id_usuario |
| empleado | tiene | descuento | 1 : 0..N | descuento.id_empleado NOT NULL |
| periodo | incluye | recibo | 1 : 0..N | recibo.id_periodo NOT NULL |
| empleado | cobra | recibo | 1 : 0..N | recibo.id_empleado NOT NULL |
| recibo | se desglosa en | desglose | 1 : 1..N | desglose.id_recibo (parte de la PK) |
| concepto | clasifica | desglose | 1 : 0..N | desglose.clave_concepto (parte de la PK) |
| descuento | se cobra en | desglose | 0..1 : 0..N | desglose.id_descuento |

> RECIBO y CONCEPTO forman una relación muchos a muchos: un recibo lleva varios conceptos y un concepto aparece en muchos recibos. DESGLOSE es la entidad asociativa que la resuelve y además guarda datos propios (importe, parte exenta, la cuenta).

# Los diagramas

## Diagrama entidad-relación

**Las entidades con sus atributos y cada relación con su verbo, en notación pata de gallo.** Aquí no hay llaves foráneas: esas aparecen al pasar al modelo lógico. Los atributos subrayados son identificadores. El dibujo es vectorial: se puede ampliar en el lector sin que pierda nitidez.

![Modelo entidad-relación de Raya 2.0](../diagramas/datos/ER_conceptual.svg)

## Diagrama relacional

**Las 11 tablas como quedan en PostgreSQL: columnas, tipos y llaves.** PK es llave primaria, FK foránea, UQ única y NN que no acepta nulos. Las restricciones UNIQUE de varias columnas van al pie de su tabla. Se genera leyendo la base (`herramientas/diagramas.py`), así nunca se queda atrás del esquema.

![Modelo relacional de Raya 2.0](../diagramas/datos/relacional.svg)

## El modelo lógico en brModelo

**El mismo modelo, como lo dejó la conversión automática de brModelo.** Coincide tabla por tabla y columna por columna con el diagrama relacional anterior; la diferencia es la notación (la de brModelo marca la cardinalidad con pares (mín, máx)).

![Modelo lógico generado por brModelo edición CASE](capturas/14_brmodelo_logico.png)

# Las reglas que cuida la base

## Reglas en cada tabla (CHECK y UNIQUE)

**Lo que nunca puede pasar, la base lo rechaza aunque alguien entre sin la aplicación.**

| Regla | Dónde | Por qué |
|---|---|---|
| RFC, CURP y NSS con su formato oficial y sin repetirse | empleado | Datos fiscales y del IMSS |
| Transferencia exige CLABE | empleado | Art. 101 LFT |
| BAJA si y solo si hay fecha de baja | empleado | Baja lógica: nunca DELETE |
| Nadie es su propio jefe | empleado | Relación recursiva sana |
| El hash empieza con `$argon2id$` | usuario | Que nunca se guarde una contraseña en claro |
| Un usuario EMPLEADO siempre es un empleado | usuario | Para "Mis recibos" |
| La semana empieza en lunes y dura 7 días | periodo | Nómina semanal |
| Autorizada si y solo si tiene fecha y autor | periodo | Rastro de quién autorizó |
| Quien captura no revisa | incidencia | Separación de funciones |
| Una incidencia rechazada lleva el motivo | incidencia | Se le explica a quien la capturó |
| Un préstamo siempre tiene total | descuento | Saber cuándo termina |
| Neto = percepciones − deducciones, nunca negativo | recibo | El recibo cuadra |
| La parte exenta no pasa del importe | desglose | Base gravable correcta |

## Triggers

**Cuatro reglas viven en triggers porque necesitan mirar otras filas o el estado anterior.** Están en `bd/03_reglas.sql`.

- **Bitácora** (`registrar_en_bitacora`): en empleado, usuario, descuento, periodo e incidencia guarda la fila antes y después en JSONB, el usuario de la aplicación y la fecha. Es `SECURITY DEFINER`: la aplicación no tiene permiso de escribir en la bitácora, pero el trigger sí. Nunca copia hashes de contraseñas.
- **Camino de la semana** (`validar_transicion_periodo`): ABIERTO → CALCULADO → AUTORIZADO → PAGADO, y de CALCULADO se puede regresar a ABIERTO. Antes de autorizar revisa que cada recibo cuadre con sus renglones; antes de pagar, que todos estén timbrados.
- **Semana congelada** (`proteger_recibo`, `proteger_desglose`): con la semana autorizada o pagada nadie cambia recibos ni renglones; la única excepción es poner el timbre al pagar. También revisa que un renglón solo cobre descuentos del empleado de ese recibo.
- **Incidencias** (`validar_incidencia`): solo se capturan con la semana abierta, y faltas más incapacidad no pasan de 7 días.

## Vistas y permisos

**Las vistas calculan lo que no se guarda; los permisos dan a la aplicación solo lo que necesita.**

| Vista | Para qué |
|---|---|
| v_empleado | Empleado con su área, puesto y jefe |
| v_saldo_descuento | Saldo de cada descuento = total − lo cobrado en semanas pagadas |
| v_recibo_detalle | Renglones del recibo con nombre y clave del SAT |
| v_nomina_por_area | Totales de una semana por área |

La aplicación entra como `raya_app`, no como `postgres`. Puede leer todo, insertar y cambiar en las tablas de trabajo, y borrar solo recibos, renglones e incidencias (y los triggers impiden hacerlo en semanas cerradas). No puede escribir en la bitácora ni en el catálogo de conceptos.

## Normalización

**El modelo está en tercera forma normal**, con dos excepciones conscientes que se documentan:

- **recibo.salario_diario y recibo.sbc** repiten el salario del empleado. Es una *copia del momento*: si mañana le suben el sueldo, el recibo de la semana pasada debe seguir diciendo con cuánto se pagó.
- **recibo.total_percepciones, total_deducciones y neto** se pueden calcular sumando el desglose. Se guardan porque el recibo timbrado es un documento cerrado; el trigger de autorización verifica que cuadren.

> La propia herramienta CASE señala estos casos en *Revisar el modelo* ("si es una copia del momento, está bien y conviene documentarlo").
