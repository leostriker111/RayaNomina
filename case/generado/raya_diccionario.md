# Diccionario de datos: raya_logico

Generado por brModelo (edicion CASE). 11 tablas.

## area

| Columna | Tipo | Nulos | Llave | Descripción |
|---|---|---|---|---|
| id_area | INTEGER | no | PK |  |
| nombre | VARCHAR(60) | no |  |  |

## puesto

| Columna | Tipo | Nulos | Llave | Descripción |
|---|---|---|---|---|
| id_puesto | INTEGER | no | PK |  |
| nombre | VARCHAR(60) | no |  |  |
| salario_minimo | NUMERIC(10,2) | no |  |  |
| salario_maximo | NUMERIC(10,2) | no |  |  |

## empleado

| Columna | Tipo | Nulos | Llave | Descripción |
|---|---|---|---|---|
| id_empleado | INTEGER | no | PK |  |
| numero_empleado | VARCHAR(6) | no |  |  |
| nombre | VARCHAR(60) | no |  |  |
| apellidos | VARCHAR(80) | no |  |  |
| rfc | CHAR(13) | no |  |  |
| curp | CHAR(18) | no |  |  |
| nss | CHAR(11) | no |  |  |
| correo | VARCHAR(120) | no |  |  |
| fecha_ingreso | DATE | no |  |  |
| salario_diario | NUMERIC(10,2) | no |  |  |
| sindicalizado | BOOLEAN | no |  |  |
| forma_pago | VARCHAR(13) | no |  |  |
| clabe | CHAR(18) | sí |  |  |
| estatus | VARCHAR(6) | no |  |  |
| fecha_baja | DATE | sí |  |  |
| id_jefe | INTEGER | sí | FK → empleado.id_empleado |  |
| id_area | INTEGER | no | FK → area.id_area |  |
| id_puesto | INTEGER | no | FK → puesto.id_puesto |  |

## usuario

| Columna | Tipo | Nulos | Llave | Descripción |
|---|---|---|---|---|
| id_usuario | INTEGER | no | PK |  |
| correo | VARCHAR(120) | no |  |  |
| nombre | VARCHAR(120) | no |  |  |
| hash_contrasena | VARCHAR(255) | no |  |  |
| rol | VARCHAR(10) | no |  |  |
| activo | BOOLEAN | no |  |  |
| intentos_fallidos | SMALLINT | no |  |  |
| bloqueado_hasta | TIMESTAMP | sí |  |  |
| hash_codigo | VARCHAR(255) | sí |  |  |
| codigo_vence_en | TIMESTAMP | sí |  |  |
| id_empleado | INTEGER | sí | FK → empleado.id_empleado |  |

## periodo

| Columna | Tipo | Nulos | Llave | Descripción |
|---|---|---|---|---|
| id_periodo | INTEGER | no | PK |  |
| anio | SMALLINT | no |  |  |
| numero | SMALLINT | no |  |  |
| fecha_inicio | DATE | no |  |  |
| fecha_fin | DATE | no |  |  |
| fecha_pago | DATE | no |  |  |
| estado | VARCHAR(10) | no |  |  |
| autorizado_en | TIMESTAMP | sí |  |  |
| motivo_rechazo | VARCHAR(300) | sí |  |  |
| id_usuario | INTEGER | sí | FK → usuario.id_usuario |  |

## incidencia

| Columna | Tipo | Nulos | Llave | Descripción |
|---|---|---|---|---|
| id_incidencia | INTEGER | no | PK |  |
| tipo | VARCHAR(11) | no |  |  |
| cantidad | NUMERIC(5,2) | no |  |  |
| estado | VARCHAR(9) | no |  |  |
| comentario | VARCHAR(300) | sí |  |  |
| capturada_en | TIMESTAMP | no |  |  |
| id_usuario_captura | INTEGER | no | FK → usuario.id_usuario |  |
| id_usuario_revisa | INTEGER | sí | FK → usuario.id_usuario |  |
| id_empleado | INTEGER | no | FK → empleado.id_empleado |  |
| id_periodo | INTEGER | no | FK → periodo.id_periodo |  |

## recibo

| Columna | Tipo | Nulos | Llave | Descripción |
|---|---|---|---|---|
| id_recibo | INTEGER | no | PK |  |
| dias_pagados | NUMERIC(7,4) | no |  |  |
| salario_diario | NUMERIC(10,2) | no |  |  |
| sbc | NUMERIC(10,2) | no |  |  |
| total_percepciones | NUMERIC(12,2) | no |  |  |
| total_deducciones | NUMERIC(12,2) | no |  |  |
| neto | NUMERIC(12,2) | no |  |  |
| uuid_timbre | UUID | sí |  |  |
| timbrado_en | TIMESTAMP | sí |  |  |
| id_empleado | INTEGER | no | FK → empleado.id_empleado |  |
| id_periodo | INTEGER | no | FK → periodo.id_periodo |  |

## descuento

| Columna | Tipo | Nulos | Llave | Descripción |
|---|---|---|---|---|
| id_descuento | INTEGER | no | PK |  |
| tipo | VARCHAR(9) | no |  |  |
| monto_semanal | NUMERIC(10,2) | no |  |  |
| monto_total | NUMERIC(12,2) | sí |  |  |
| fecha_inicio | DATE | no |  |  |
| activo | BOOLEAN | no |  |  |
| id_empleado | INTEGER | no | FK → empleado.id_empleado |  |

## concepto

| Columna | Tipo | Nulos | Llave | Descripción |
|---|---|---|---|---|
| clave | VARCHAR(20) | no | PK |  |
| nombre | VARCHAR(60) | no |  |  |
| tipo | VARCHAR(10) | no |  |  |
| clave_sat | CHAR(3) | no |  |  |

## desglose

| Columna | Tipo | Nulos | Llave | Descripción |
|---|---|---|---|---|
| id_recibo | INTEGER | no | PK, FK → recibo.id_recibo |  |
| clave_concepto | VARCHAR(20) | no | PK, FK → concepto.clave |  |
| importe | NUMERIC(12,2) | no |  |  |
| importe_exento | NUMERIC(12,2) | no |  |  |
| detalle | TEXT | no |  |  |
| id_descuento | INTEGER | sí | FK → descuento.id_descuento |  |

## bitacora

| Columna | Tipo | Nulos | Llave | Descripción |
|---|---|---|---|---|
| id_bitacora | BIGINT | no | PK |  |
| tabla | VARCHAR(40) | no |  |  |
| id_registro | VARCHAR(40) | no |  |  |
| accion | VARCHAR(6) | no |  |  |
| antes | JSONB | sí |  |  |
| despues | JSONB | sí |  |  |
| id_usuario_app | INTEGER | sí |  |  |
| usuario_bd | VARCHAR(63) | no |  |  |
| fecha | TIMESTAMP | no |  |  |

