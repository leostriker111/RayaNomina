# Propuesta del modelo de datos de Raya 2.0 (para revisión)

## Contexto

Raya es un sistema de nómina para una panadería ficticia de 40 trabajadores en Puebla,
México. Es el proyecto final de la asignatura Administración de Bases de Datos (licenciatura).
La versión 1.0 tenía 37 tablas repartidas en dos bases de datos (`nomina` y `nomina_acceso`):
parámetros legales por año, prestaciones con excepciones por puesto y por empleado, contratos,
historial de salarios, CFDI con cancelaciones, correos, almacén de archivos, checador, etc.

El profesor pidió algo que un estudiante pueda revisar a ojo. La versión 2.0 debe quedarse con
lo esencial, sin verse raquítica. La regla para decidir fue esta:

> Va en la base lo que **cambia con el uso** y lo que hay que **poder consultar o auditar
> después** (personas, periodos, recibos, incidencias). Va en la aplicación lo que **es fijo
> o se calcula** (tarifas de ley, catálogos de permisos, archivos que se pueden volver a generar).

Motor: PostgreSQL 16+. Una sola base: `raya`.

## Lo que hace el sistema 2.0 (alcance)

1. RH da de alta, edita y da de baja empleados (baja lógica: nunca se borran).
2. Un supervisor captura incidencias de la semana (faltas, incapacidades, horas extra); RH
   las aprueba o rechaza. Quien captura no puede aprobar.
3. Nóminas abre la semana, calcula los recibos (sueldo, horas extra, ISR con subsidio, IMSS del
   trabajador, cuota sindical y descuentos fijos), y la manda a autorizar.
4. Dirección autoriza o rechaza la semana. Autorizada, ya nadie puede tocar sus recibos.
5. Nóminas la marca como pagada: se "timbra" (simulado, se guarda un UUID), se genera el PDF de
   cada recibo y el archivo de pago del banco (estos archivos se generan, no se guardan en la base).
6. El empleado entra y ve sus recibos.
7. Seguridad: contraseñas con Argon2id, bloqueo tras 5 intentos, recuperación por código.
8. Bitácora de cambios en tablas sensibles llenada por triggers (la app no puede escribirla).

Nómina **semanal** únicamente.

## Tablas (11)

### 1. `area` — departamento o centro de costo
- `id_area` PK, `nombre` UNIQUE NOT NULL.

### 2. `puesto` — puesto con su tabulador
- `id_puesto` PK, `nombre` UNIQUE, `salario_minimo`, `salario_maximo` (CHECK max >= min).

### 3. `empleado`
- `id_empleado` PK, `numero_empleado` UNIQUE, `nombre`, `apellidos`,
  `rfc` UNIQUE (CHECK formato), `curp` UNIQUE (CHECK formato), `nss` UNIQUE (11 dígitos),
  `correo`, `fecha_ingreso`, `salario_diario` (> 0), `sindicalizado` BOOLEAN,
  `forma_pago` CHECK IN ('TRANSFERENCIA','EFECTIVO'), `clabe` CHAR(18) NULL
  (CHECK: si es transferencia, la CLABE es obligatoria),
  `estatus` CHECK IN ('ACTIVO','BAJA'), `fecha_baja` (CHECK: BAJA <=> fecha_baja no nula),
  `id_area` FK NOT NULL, `id_puesto` FK NOT NULL, `id_jefe` FK a empleado NULL (CHECK distinto de sí mismo).
- El banco se deduce de los 3 primeros dígitos de la CLABE (en la app), no hace falta tabla.
- El salario va aquí, no en un historial: los cambios quedan en la bitácora (antes/después).
- La validación "el salario está dentro del tabulador del puesto" va en la app (avisa), no en la
  base, porque el tabulador puede cambiar después y no debe invalidar a los empleados viejos.

### 4. `usuario` — quien entra al sistema
- `id_usuario` PK, `correo` UNIQUE, `nombre`, `hash_contrasena` (CHECK empieza con `$argon2id$`),
  `rol` CHECK IN ('DIRECCION','RH','NOMINAS','SUPERVISOR','EMPLEADO'),
  `id_empleado` FK UNIQUE NULL (un usuario EMPLEADO es exactamente un empleado: relación 1 a 0..1),
  `activo`, `intentos_fallidos`, `bloqueado_hasta`,
  `hash_codigo_recuperacion` NULL, `codigo_vence_en` NULL.
- CHECK: `rol = 'EMPLEADO'` implica `id_empleado` no nulo.
- Qué puede hacer cada rol se define en la app (un diccionario), no en tablas `rol/permiso/rol_permiso`.

### 5. `periodo` — una semana de nómina
- `id_periodo` PK, `anio`, `numero` (1..53), UNIQUE (anio, numero),
  `fecha_inicio`, `fecha_fin` (= inicio + 6), `fecha_pago`,
  `estado` CHECK IN ('ABIERTO','CALCULADO','AUTORIZADO','PAGADO'),
  `autorizado_por` FK usuario NULL, `autorizado_en` NULL, `motivo_rechazo` NULL.
- CHECK: estado en (AUTORIZADO, PAGADO) <=> autorizado_en no nulo.
- Trigger: solo permite las transiciones ABIERTO→CALCULADO, CALCULADO→CALCULADO (recalcular),
  CALCULADO→ABIERTO (rechazo de Dirección), CALCULADO→AUTORIZADO, AUTORIZADO→PAGADO.

### 6. `incidencia` — algo que pasó en la semana y cambia el pago
- `id_incidencia` PK, `id_empleado` FK, `id_periodo` FK,
  `tipo` CHECK IN ('FALTA','INCAPACIDAD','HORAS_EXTRA'), `cantidad` (> 0; días u horas),
  `estado` CHECK IN ('CAPTURADA','APROBADA','RECHAZADA'),
  `capturada_por` FK usuario, `revisada_por` FK usuario NULL, `comentario`.
- CHECK: revisada_por <> capturada_por (separación de funciones).
- CHECK: CAPTURADA <=> revisada_por nulo; RECHAZADA => comentario no nulo.
- CHECK: FALTA e INCAPACIDAD <= 7 días; HORAS_EXTRA <= 24.

### 7. `descuento` — descuento fijo recurrente (INFONAVIT, FONACOT, préstamo)
- `id_descuento` PK, `id_empleado` FK, `tipo` CHECK IN ('INFONAVIT','FONACOT','PRESTAMO'),
  `monto_semanal` (> 0), `saldo` NULL (NULL = sin límite, como INFONAVIT), `activo`.
- Al pagar la semana, la app resta lo descontado del saldo; si llega a 0, se desactiva.

### 8. `concepto` — catálogo de renglones del recibo
- `clave` PK (SUELDO, HORAS_EXTRA_DOBLES, HORAS_EXTRA_TRIPLES, ISR, IMSS, CUOTA_SINDICAL,
  INFONAVIT, FONACOT, PRESTAMO), `nombre`, `tipo` CHECK IN ('PERCEPCION','DEDUCCION'),
  `clave_sat` CHAR(3).

### 9. `recibo` — lo que se le paga a un empleado en una semana (asociativa periodo-empleado)
- `id_recibo` PK, `id_periodo` FK, `id_empleado` FK, UNIQUE (id_periodo, id_empleado),
  `dias_pagados`, `salario_diario` (copia del momento), `sbc`,
  `total_percepciones`, `total_deducciones`, `neto`,
  `uuid_timbre` UUID UNIQUE NULL, `timbrado_en` NULL.
- CHECK: neto = percepciones - deducciones; neto >= 0.
- Trigger: si el periodo ya está AUTORIZADO o PAGADO, no se pueden insertar, cambiar ni borrar
  recibos (excepto poner el UUID del timbre al pasar a PAGADO).

### 10. `recibo_concepto` — cada renglón del recibo (N:M recibo-concepto)
- PK (`id_recibo`, `clave_concepto`), `importe_gravado`, `importe_exento`,
  `detalle` (la cuenta hecha, en texto, para poder explicarla).

### 11. `bitacora` — auditoría
- `id_bitacora` PK, `tabla`, `id_registro`, `accion` (ALTA/CAMBIO/BAJA), `antes` JSONB,
  `despues` JSONB, `id_usuario_app`, `usuario_bd`, `fecha`.
- La llenan triggers en `empleado`, `descuento`, `periodo` y `usuario`. El usuario de la app
  solo puede leerla.

## Relaciones (con su verbo)

| Origen | Verbo | Destino | Cardinalidad |
|---|---|---|---|
| área | agrupa | empleado | 1 : N |
| puesto | es ocupado por | empleado | 1 : N |
| empleado | es jefe de | empleado | 1 : N (recursiva, opcional) |
| empleado | accede como | usuario | 1 : 0..1 |
| empleado | presenta | incidencia | 1 : N |
| periodo | registra | incidencia | 1 : N |
| usuario | captura | incidencia | 1 : N |
| usuario | revisa | incidencia | 1 : N (opcional) |
| empleado | tiene | descuento | 1 : N |
| usuario | autoriza | periodo | 1 : N (opcional) |
| periodo | incluye | recibo | 1 : N |
| empleado | cobra | recibo | 1 : N |
| recibo | se desglosa en | concepto (vía recibo_concepto) | N : M |

## Qué se fue a la aplicación (y por qué)

| Antes (tablas) | Ahora | Razón |
|---|---|---|
| parametro_anual, valor_uma, tarifa_isr, cuota_imss, cuota_cesantia, dia_festivo | `parametros_2026.py` | Son valores fijos que publica el gobierno una vez al año; nadie los captura en pantalla. |
| rol, permiso, rol_permiso | diccionario en `seguridad.py` + columna `usuario.rol` | 5 roles fijos; nadie los edita. |
| intento_acceso, codigo_recuperacion | columnas en `usuario` | Basta saber intentos fallidos y el código vigente. |
| banco | diccionario de 3 dígitos de CLABE | Solo se usa para mostrar el nombre. |
| archivo, documento, cfdi, correo, dispersion, certificado_csd | se generan al vuelo; en la base solo `recibo.uuid_timbre` | Un PDF o XML se puede volver a generar desde los datos. |
| contrato, historial_salario | columnas en `empleado` + bitácora | La bitácora ya guarda el salario anterior. |
| prestacion, prestacion_puesto, prestacion_empleado | prestaciones de ley fijas en la app | Todos reciben las de ley. |
| tipo_incidencia | CHECK en `incidencia.tipo` | Solo 3 tipos. |
| turno, area_supervisor, empresa | fuera | Una sola empresa; jornada de 8 h para todos; el supervisor ve todas las áreas. |

## Cálculo semanal (en la app, para que lo revisen)

- Días pagados = 7 − faltas − incapacidad (mínimo 0).
- Sueldo = salario diario × días pagados (gravado).
- Horas extra: salario por hora = salario diario / 8. Las primeras 9 horas de la semana dobles,
  las siguientes hasta 4 triples, el resto no se paga y se avisa (LFT 2026). De las dobles,
  50 % exento con tope de 5 UMA por semana (exento al 100 % si gana el salario mínimo);
  las triples gravadas al 100 %.
- SBC = salario diario × factor de integración (1 + (15 días de aguinaldo + días de vacaciones
  según antigüedad × 25 %) / 365), con piso de un salario mínimo y tope de 25 UMA.
- ISR: tarifa mensual del art. 96 LISR proporcionada a 7 / 30.4; subsidio para el empleo
  15.02 % de la UMA mensual proporcionado, solo si el ingreso mensualizado ≤ 11,492.66; el
  subsidio solo reduce el ISR, nunca lo vuelve negativo. A quien gana el mínimo no se le retiene.
- IMSS del trabajador: 0.40 % sobre el excedente de 3 UMA + 0.25 % + 0.375 % + 0.625 % + 1.125 %
  del SBC, por días pagados. A quien gana el mínimo no se le descuenta.
- Cuota sindical: 1 % del sueldo, solo a sindicalizados.
- Descuentos fijos en orden INFONAVIT, FONACOT, PRÉSTAMO; si alguno deja el neto negativo,
  no se aplica esa semana y se avisa.

## Preguntas para el revisor

1. ¿Falta alguna tabla esencial para que el sistema sea creíble como nómina? ¿Sobra alguna?
2. ¿Las cardinalidades y verbos están bien? ¿Alguna relación debería ser distinta?
3. ¿Hay alguna regla que esté en la app y debería estar en la base (o al revés)?
4. ¿Las restricciones CHECK y triggers son correctos y suficientes? ¿Algún hueco?
5. ¿El cálculo tiene algún error respecto a la ley mexicana 2026 tal como se describe?
6. ¿Está en tercera forma normal? Si algo no lo está, ¿se justifica?
