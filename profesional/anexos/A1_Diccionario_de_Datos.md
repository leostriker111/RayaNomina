---
title: "Anexo A1 · Diccionario de datos"
subtitle: "Raya · bases nomina y nomina_acceso"
author: "Raya Software · Claude Opus 5.5 (Anthropic)"
date: "Generado automáticamente desde la base de datos · documento RS-NOM-A1"
toc: true
---

# Cómo leer este anexo

Cada tabla aparece con sus columnas, el tipo de dato, si es llave primaria (PK) o foránea (FK), si admite nulos y su valor por omisión. Debajo se listan las **reglas que impone la propia base de datos**: verificaciones (`CHECK`), unicidad, relaciones con su verbo y su comportamiento al borrar, índices únicos parciales y disparadores. Que la regla esté en la base y no solo en la aplicación significa que **ningún** programa, ni siquiera una consulta escrita a mano, puede saltársela.

Las áreas aparecen en el **orden en que se llenan**: de lo general (parámetros de ley, la empresa) a lo particular (recibos, comprobantes).

# 1. Área Parámetros

Valores que fija la ley cada año (UMA, salario mínimo, tarifas). Se cargan antes que todo.

| Tabla | Descripción | Columnas |
|---|---|---|
| `cuota_cesantia` | Cuota patronal de cesantía y vejez por rango de SBC (transitorio DOF 16-12-2020) | 5 |
| `cuota_imss` | Cuotas obrero-patronales del IMSS por ramo de seguro (excepto cesantía) | 6 |
| `dia_festivo` | Días de descanso obligatorio (art. 74 LFT) | 3 |
| `parametro_anual` | Valores legales que cambian cada año: salario mínimo, jornada, subsidio | 10 |
| `tarifa_isr` | Tarifa MENSUAL del art. 96 LISR (Anexo 8 RMF); para otros periodos se proporciona | 6 |
| `valor_uma` | Unidad de Medida y Actualización; cambia cada 1 de febrero (INEGI) | 5 |

### 1.1 `cuota_cesantia`

Cuota patronal de cesantía y vejez por rango de SBC (transitorio DOF 16-12-2020)  
*Renglones en la base de demostración: 8*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `anio` | SMALLINT | PK FK | no |  |  |
| `renglon` | SMALLINT | PK | no |  |  |
| `hasta_veces` | NUMERIC(5,2) |  | sí |  | NULL = "4.01 UMA en adelante" |
| `unidad` | VARCHAR(3) |  | no |  |  |
| `porcentaje_patron` | NUMERIC(7,4) |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (unidad IN ('SM', 'UMA'))`
- Relación «escalona»: `FOREIGN KEY (anio) REFERENCES parametro_anual(anio) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

### 1.2 `cuota_imss`

Cuotas obrero-patronales del IMSS por ramo de seguro (excepto cesantía)  
*Renglones en la base de demostración: 9*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `anio` | SMALLINT | PK FK | no |  |  |
| `ramo` | VARCHAR(40) | PK | no |  |  |
| `base` | VARCHAR(16) |  | no |  |  |
| `porcentaje_patron` | NUMERIC(7,4) |  | no |  |  |
| `porcentaje_obrero` | NUMERIC(7,4) |  | no |  |  |
| `fundamento` | VARCHAR(80) |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (base IN ('SBC', 'UMA', 'EXCEDENTE_3UMA'))`
- Verificación: `CHECK (porcentaje_obrero >= 0)`
- Verificación: `CHECK (porcentaje_patron >= 0)`
- Relación «fija»: `FOREIGN KEY (anio) REFERENCES parametro_anual(anio) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

### 1.3 `dia_festivo`

Días de descanso obligatorio (art. 74 LFT)  
*Renglones en la base de demostración: 7*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `fecha` | DATE | PK | no |  |  |
| `descripcion` | VARCHAR(80) |  | no |  |  |
| `fundamento` | VARCHAR(40) |  | no | 'Art. 74 LFT' |  |

### 1.4 `parametro_anual`

Valores legales que cambian cada año: salario mínimo, jornada, subsidio  
*Renglones en la base de demostración: 1*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `anio` | SMALLINT | PK | no |  |  |
| `salario_minimo_general` | NUMERIC(8,2) |  | no |  |  |
| `salario_minimo_frontera` | NUMERIC(8,2) |  | no |  |  |
| `jornada_maxima_semanal` | SMALLINT |  | no |  |  |
| `horas_extra_dobles_max` | SMALLINT |  | no |  |  |
| `horas_extra_triples_max` | SMALLINT |  | no | 4 |  |
| `subsidio_porcentaje_uma` | NUMERIC(6,3) |  | no |  |  |
| `subsidio_tope_ingreso` | NUMERIC(10,2) |  | no |  |  |
| `tope_sbc_en_umas` | SMALLINT |  | no | 25 |  |
| `fuente` | TEXT |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((anio >= 2020) AND (anio <= 2100))`
- Verificación: `CHECK ((horas_extra_dobles_max >= 9) AND (horas_extra_dobles_max <= 12))`
- Verificación: `CHECK ((jornada_maxima_semanal >= 40) AND (jornada_maxima_semanal <= 48))`
- Verificación: `CHECK (salario_minimo_frontera > 0)`
- Verificación: `CHECK (salario_minimo_general > 0)`

### 1.5 `tarifa_isr`

Tarifa MENSUAL del art. 96 LISR (Anexo 8 RMF); para otros periodos se proporciona  
*Renglones en la base de demostración: 11*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_tarifa` | INTEGER | PK | no |  |  |
| `anio` | SMALLINT | FK | no |  |  |
| `limite_inferior` | NUMERIC(12,2) |  | no |  |  |
| `limite_superior` | NUMERIC(12,2) |  | sí |  | NULL en el último renglón ("en adelante") |
| `cuota_fija` | NUMERIC(12,2) |  | no |  |  |
| `porcentaje_excedente` | NUMERIC(5,2) |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((limite_superior IS NULL) OR (limite_superior > limite_inferior))`
- Verificación: `CHECK (cuota_fija >= 0)`
- Verificación: `CHECK (limite_inferior >= 0)`
- Verificación: `CHECK ((porcentaje_excedente >= 0) AND (porcentaje_excedente <= 35))`
- Relación «publica»: `FOREIGN KEY (anio) REFERENCES parametro_anual(anio) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (anio, limite_inferior)`

### 1.6 `valor_uma`

Unidad de Medida y Actualización; cambia cada 1 de febrero (INEGI)  
*Renglones en la base de demostración: 2*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `vigente_desde` | DATE | PK | no |  |  |
| `diaria` | NUMERIC(8,2) |  | no |  |  |
| `mensual` | NUMERIC(10,2) |  | no |  |  |
| `anual` | NUMERIC(12,2) |  | no |  |  |
| `fuente` | TEXT |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (diaria > 0)`

# 2. Área Organización

La empresa y su estructura: áreas, puestos, turnos y su certificado de sello digital.

| Tabla | Descripción | Columnas |
|---|---|---|
| `area` | Área o centro de costo (planta, sucursal, reparto, administración) | 5 |
| `area_supervisor` | Qué supervisor puede capturar incidencias de qué área (N:M área-usuario) | 2 |
| `certificado_csd` | Certificado de Sello Digital de la empresa; la contraseña de la llave NO se guarda | 8 |
| `empresa` | Empresa cliente (el patrón). La app empieza vacía: la da de alta el proveedor | 13 |
| `puesto` | Puesto con su tabulador (rango de salario) y riesgo | 7 |
| `turno` | Turno con horario; el tipo de jornada limita las horas (art. 61 LFT) | 8 |

### 2.1 `area`

Área o centro de costo (planta, sucursal, reparto, administración)  
*Renglones en la base de demostración: 6*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_area` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `clave` | VARCHAR(10) |  | no |  |  |
| `nombre` | VARCHAR(80) |  | no |  |  |
| `es_centro_costo` | BOOLEAN |  | no | true |  |

**Reglas que impone la base:**

- Relación «organiza»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empresa, clave)`

### 2.2 `area_supervisor`

Qué supervisor puede capturar incidencias de qué área (N:M área-usuario)  
*Renglones en la base de demostración: 5*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_area` | INTEGER | PK FK | no |  |  |
| `id_usuario` | INTEGER | PK | no |  | usuario de la base nomina_acceso: no puede llevar FK entre bases |

**Reglas que impone la base:**

- Relación «supervisa»: `FOREIGN KEY (id_area) REFERENCES area(id_area) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

### 2.3 `certificado_csd`

Certificado de Sello Digital de la empresa; la contraseña de la llave NO se guarda  
*Renglones en la base de demostración: 1*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_certificado` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `numero_certificado` | CHAR(20) |  | no |  |  |
| `valido_desde` | TIMESTAMP |  | no |  |  |
| `valido_hasta` | TIMESTAMP |  | no |  |  |
| `id_archivo_cer` | BIGINT | FK | no |  |  |
| `id_archivo_key` | BIGINT | FK | no |  |  |
| `activo` | BOOLEAN |  | no | true |  |

**Reglas que impone la base:**

- Verificación: `CHECK (valido_hasta > valido_desde)`
- Verificación: `CHECK (numero_certificado ~ '^[0-9]{20}$')`
- Relación «guarda .cer»: `FOREIGN KEY (id_archivo_cer) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «firma con»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «guarda .key»: `FOREIGN KEY (id_archivo_key) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_archivo_cer)`
- Único: `UNIQUE (id_archivo_key)`
- Único: `UNIQUE (numero_certificado)`
- Índice único parcial: `btree (id_empresa) WHERE activo`

### 2.4 `empresa`

Empresa cliente (el patrón). La app empieza vacía: la da de alta el proveedor  
*Renglones en la base de demostración: 1*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_empresa` | INTEGER | PK | no |  |  |
| `rfc` | CHAR(12) |  | no |  |  |
| `razon_social` | VARCHAR(200) |  | no |  |  |
| `nombre_comercial` | VARCHAR(80) |  | sí |  |  |
| `regimen_fiscal` | CHAR(3) |  | no | '601'::bpchar |  |
| `registro_patronal` | CHAR(11) |  | no |  |  |
| `clase_riesgo` | SMALLINT |  | no |  |  |
| `prima_riesgo` | NUMERIC(7,5) |  | no |  | Prima del seguro de riesgos de trabajo en %, la determina la empresa cada año (art. 72 LSS) |
| `entidad_federativa` | CHAR(3) |  | no |  | clave c_Estado del SAT: PUE, CMX, MEX... |
| `codigo_postal` | CHAR(5) |  | no |  |  |
| `zona_salarial` | VARCHAR(8) |  | no | 'GENERAL' |  |
| `tasa_isn` | NUMERIC(4,2) |  | no |  |  |
| `registrada_en` | TIMESTAMP |  | no | now() |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((clase_riesgo >= 1) AND (clase_riesgo <= 5))`
- Verificación: `CHECK (codigo_postal ~ '^[0-9]{5}$')`
- Verificación: `CHECK ((prima_riesgo >= 0.5) AND (prima_riesgo <= 15))`
- Verificación: `CHECK (rfc ~ '^[A-ZÑ&]{3}[0-9]{6}[A-Z0-9]{3}$')`
- Verificación: `CHECK ((tasa_isn >= 0) AND (tasa_isn <= 10))`
- Verificación: `CHECK (zona_salarial IN ('GENERAL', 'FRONTERA'))`
- Único: `UNIQUE (registro_patronal)`
- Único: `UNIQUE (rfc)`

### 2.5 `puesto`

Puesto con su tabulador (rango de salario) y riesgo  
*Renglones en la base de demostración: 15*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_puesto` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `nombre` | VARCHAR(80) |  | no |  |  |
| `riesgo_puesto` | CHAR(2) |  | no | '02'::bpchar | c_RiesgoPuesto: 01..05, 99 |
| `salario_minimo` | NUMERIC(10,2) |  | no |  |  |
| `salario_maximo` | NUMERIC(10,2) |  | no |  |  |
| `es_direccion` | BOOLEAN |  | no | false | permite prueba de 180 días (art. 39-A) |

**Reglas que impone la base:**

- Verificación: `CHECK (salario_maximo >= salario_minimo)`
- Verificación: `CHECK (salario_minimo > 0)`
- Relación «define»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empresa, nombre)`

### 2.6 `turno`

Turno con horario; el tipo de jornada limita las horas (art. 61 LFT)  
*Renglones en la base de demostración: 4*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_turno` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `nombre` | VARCHAR(40) |  | no |  |  |
| `tipo_jornada` | CHAR(2) |  | no |  | c_TipoJornada: diurna, nocturna, mixta |
| `hora_entrada` | TIME |  | no |  |  |
| `hora_salida` | TIME |  | no |  |  |
| `horas_diarias` | NUMERIC(3,1) |  | no |  |  |
| `dia_descanso` | SMALLINT |  | no | 0 | 0 = domingo |

**Reglas que impone la base:**

- Verificación: `CHECK (((tipo_jornada = '01') AND (horas_diarias <= 8)) OR ((tipo_jornada = '02') AND (horas_diarias <= 7)) OR ((tipo_jornada = '03') AND (horas_diarias <= 7.5)))`
- Verificación: `CHECK ((dia_descanso >= 0) AND (dia_descanso <= 6))`
- Verificación: `CHECK ((horas_diarias >= 1) AND (horas_diarias <= 8))`
- Verificación: `CHECK (tipo_jornada IN ('01', '02', '03'))`
- Relación «programa»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empresa, nombre)`

# 3. Área Archivos

Referencias a los archivos del almacén en disco (el archivo no vive en la base).

| Tabla | Descripción | Columnas |
|---|---|---|
| `archivo` | Referencia a un archivo del almacén en disco: ruta, tamaño y huella SHA-256 (el archivo NO vive en la base) | 10 |

### 3.1 `archivo`

Referencia a un archivo del almacén en disco: ruta, tamaño y huella SHA-256 (el archivo NO vive en la base)  
*Renglones en la base de demostración: 515*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_archivo` | BIGINT | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `categoria` | VARCHAR(16) |  | no |  |  |
| `ruta_relativa` | VARCHAR(300) |  | no |  |  |
| `nombre_original` | VARCHAR(200) |  | no |  |  |
| `tipo_mime` | VARCHAR(80) |  | no |  |  |
| `tamano_bytes` | BIGINT |  | no |  |  |
| `sha256` | CHAR(64) |  | no |  |  |
| `creado_en` | TIMESTAMP |  | no | now() |  |
| `creado_por` | INTEGER |  | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (categoria IN ('CFDI_XML', 'RECIBO_PDF', 'EXPEDIENTE', 'CSD', 'DISPERSION', 'CORREO', 'CHECADOR', 'LOGO'))`
- Verificación: `CHECK (sha256 ~ '^[0-9a-f]{64}$')`
- Verificación: `CHECK (tamano_bytes >= 0)`
- Relación «almacena»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (ruta_relativa)`

# 4. Área Personal

El trabajador, su contrato, su historial salarial, su forma de pago y sus créditos.

| Tabla | Descripción | Columnas |
|---|---|---|
| `banco` | Catálogo c_Banco del SAT | 3 |
| `contrato` | Contrato laboral (art. 35 LFT) con su tipo SAT, modalidad y salario pactado | 13 |
| `credito` | Descuento recurrente: INFONAVIT, FONACOT, préstamo, pensión alimenticia o daño a cobrar | 11 |
| `cuenta_pago` | Forma de pago que ELIGIÓ el trabajador, con evidencia de su consentimiento (art. 101 LFT) | 9 |
| `documento` | Expediente: qué documento es; el archivo está en el almacén (1:1 con archivo) | 4 |
| `empleado` | Trabajador; nunca se borra, se da de baja (baja lógica) | 25 |
| `historial_salario` | Cada cambio de salario es un renglón nuevo: nunca se sobrescribe | 7 |

### 4.1 `banco`

Catálogo c_Banco del SAT  
*Renglones en la base de demostración: 103*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `clave` | CHAR(3) | PK | no |  |  |
| `nombre_corto` | VARCHAR(40) |  | no |  |  |
| `razon_social` | VARCHAR(200) |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (clave ~ '^[0-9]{3}$')`

### 4.2 `contrato`

Contrato laboral (art. 35 LFT) con su tipo SAT, modalidad y salario pactado  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_contrato` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `tipo_contrato` | CHAR(2) |  | no |  |  |
| `modalidad` | VARCHAR(20) |  | no | 'NINGUNA' |  |
| `fecha_inicio` | DATE |  | no |  |  |
| `fecha_fin` | DATE |  | sí |  |  |
| `fin_modalidad` | DATE |  | sí |  |  |
| `salario_diario` | NUMERIC(10,2) |  | no |  |  |
| `periodicidad_pago` | CHAR(2) |  | no |  | semanal, quincenal |
| `tipo_regimen` | CHAR(2) |  | no | '02'::bpchar |  |
| `sindicalizado` | BOOLEAN |  | no | false |  |
| `vigente` | BOOLEAN |  | no | true |  |
| `id_archivo_firmado` | BIGINT | FK | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((tipo_contrato <> ALL (ARRAY['02', '03', '04'])) OR (fecha_fin IS NOT NULL))`
- Verificación: `CHECK ((fecha_fin IS NULL) OR (fecha_fin > fecha_inicio))`
- Verificación: `CHECK ((modalidad = 'NINGUNA') = (fin_modalidad IS NULL))`
- Verificación: `CHECK ((fin_modalidad IS NULL) OR (fin_modalidad <= (fecha_inicio + 180)))`
- Verificación: `CHECK (modalidad IN ('NINGUNA', 'PRUEBA', 'CAPACITACION_INICIAL'))`
- Verificación: `CHECK (periodicidad_pago IN ('02', '04'))`
- Verificación: `CHECK (salario_diario > 0)`
- Verificación: `CHECK (tipo_contrato IN ('01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '99'))`
- Relación «digitaliza»: `FOREIGN KEY (id_archivo_firmado) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «firma»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Índice único parcial: `btree (id_empleado) WHERE vigente`
- Disparador `tg_auditoria_contrato` → función `registrar_auditoria()`

### 4.3 `credito`

Descuento recurrente: INFONAVIT, FONACOT, préstamo, pensión alimenticia o daño a cobrar  
*Renglones en la base de demostración: 7*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_credito` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `tipo` | VARCHAR(20) |  | no |  |  |
| `numero_credito` | VARCHAR(60) |  | sí |  | número de crédito u oficio del juzgado |
| `forma_descuento` | VARCHAR(10) |  | no |  |  |
| `valor` | NUMERIC(10,4) |  | no |  |  |
| `monto_total` | NUMERIC(12,2) |  | sí |  |  |
| `saldo` | NUMERIC(12,2) |  | sí |  |  |
| `fecha_inicio` | DATE |  | no |  |  |
| `fecha_fin` | DATE |  | sí |  |  |
| `activo` | BOOLEAN |  | no | true |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((tipo <> ALL ((ARRAY['PRESTAMO_EMPRESA', 'DANO']))) OR ((monto_total IS NOT NULL) AND (saldo IS NOT NULL)))`
- Verificación: `CHECK (forma_descuento IN ('PORCENTAJE', 'CUOTA_FIJA', 'VECES_UMA'))`
- Verificación: `CHECK (saldo >= 0)`
- Verificación: `CHECK (tipo IN ('INFONAVIT', 'FONACOT', 'PRESTAMO_EMPRESA', 'PENSION_ALIMENTICIA', 'DANO'))`
- Verificación: `CHECK (valor > 0)`
- Relación «adeuda»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Disparador `tg_auditoria_credito` → función `registrar_auditoria()`

### 4.4 `cuenta_pago`

Forma de pago que ELIGIÓ el trabajador, con evidencia de su consentimiento (art. 101 LFT)  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_cuenta` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `metodo` | VARCHAR(13) |  | no |  |  |
| `clave_banco` | CHAR(3) | FK | sí |  |  |
| `clabe` | CHAR(18) |  | sí |  |  |
| `titular` | VARCHAR(160) |  | no |  |  |
| `fecha_consentimiento` | TIMESTAMP |  | no |  |  |
| `evidencia_consentimiento` | TEXT |  | no |  |  |
| `activa` | BOOLEAN |  | no | true |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((metodo <> 'TRANSFERENCIA') OR ((clave_banco IS NOT NULL) AND (clabe IS NOT NULL) AND ("left"(clabe, 3) = clave_banco)))`
- Verificación: `CHECK (clabe ~ '^[0-9]{18}$')`
- Verificación: `CHECK (metodo IN ('TRANSFERENCIA', 'EFECTIVO', 'CHEQUE'))`
- Relación «deposita en»: `FOREIGN KEY (clave_banco) REFERENCES banco(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «elige»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Índice único parcial: `btree (id_empleado) WHERE activa`
- Disparador `tg_auditoria_cuenta` → función `registrar_auditoria()`

### 4.5 `documento`

Expediente: qué documento es; el archivo está en el almacén (1:1 con archivo)  
*Renglones en la base de demostración: 0*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_documento` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `tipo` | VARCHAR(24) |  | no |  |  |
| `id_archivo` | BIGINT | FK | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (tipo IN ('INE', 'COMPROBANTE_DOMICILIO', 'ACTA_NACIMIENTO', 'CONSTANCIA_FISCAL', 'CONTRATO_FIRMADO', 'OTRO'))`
- Relación «se guarda en»: `FOREIGN KEY (id_archivo) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «integra»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_archivo)`

### 4.6 `empleado`

Trabajador; nunca se borra, se da de baja (baja lógica)  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_empleado` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `numero_empleado` | VARCHAR(10) |  | no |  |  |
| `nombre` | VARCHAR(60) |  | no |  |  |
| `primer_apellido` | VARCHAR(60) |  | no |  |  |
| `segundo_apellido` | VARCHAR(60) |  | sí |  |  |
| `rfc` | CHAR(13) |  | no |  |  |
| `curp` | CHAR(18) |  | no |  |  |
| `nss` | CHAR(11) |  | no |  |  |
| `fecha_nacimiento` | DATE |  | no |  |  |
| `sexo` | CHAR(1) |  | no |  |  |
| `correo` | VARCHAR(120) |  | no |  |  |
| `telefono` | VARCHAR(15) |  | sí |  |  |
| `codigo_postal` | CHAR(5) |  | no |  |  |
| `domicilio` | VARCHAR(200) |  | sí |  |  |
| `estado_civil` | VARCHAR(12) |  | sí |  |  |
| `contacto_emergencia` | VARCHAR(120) |  | sí |  |  |
| `fecha_ingreso` | DATE |  | no |  |  |
| `estatus` | VARCHAR(6) |  | no | 'ACTIVO' |  |
| `fecha_baja` | DATE |  | sí |  |  |
| `motivo_baja` | VARCHAR(30) |  | sí |  |  |
| `id_area` | INTEGER | FK | no |  |  |
| `id_puesto` | INTEGER | FK | no |  |  |
| `id_turno` | INTEGER | FK | no |  |  |
| `id_jefe` | INTEGER | FK | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((estatus = 'BAJA') = (fecha_baja IS NOT NULL))`
- Verificación: `CHECK ((fecha_baja IS NULL) OR (fecha_baja >= fecha_ingreso))`
- Verificación: `CHECK ((id_jefe IS NULL) OR (id_jefe <> id_empleado))`
- Verificación: `CHECK (fecha_ingreso >= (fecha_nacimiento + '15 years'))`
- Verificación: `CHECK (codigo_postal ~ '^[0-9]{5}$')`
- Verificación: `CHECK (correo ~~ '%_@_%.__%')`
- Verificación: `CHECK (curp ~ '^[A-Z]{4}[0-9]{6}[HMX][A-Z]{5}[A-Z0-9][0-9]$')`
- Verificación: `CHECK (estado_civil IN ('SOLTERO', 'CASADO', 'UNION_LIBRE', 'DIVORCIADO', 'VIUDO'))`
- Verificación: `CHECK (estatus IN ('ACTIVO', 'BAJA'))`
- Verificación: `CHECK (motivo_baja IN ('RENUNCIA', 'TERMINO_CONTRATO', 'DESPIDO_JUSTIFICADO', 'DESPIDO_INJUSTIFICADO', 'DEFUNCION', 'JUBILACION', 'NO_ACREDITO_PRUEBA'))`
- Verificación: `CHECK (nss ~ '^[0-9]{11}$')`
- Verificación: `CHECK (rfc ~ '^[A-ZÑ&]{4}[0-9]{6}[A-Z0-9]{3}$')`
- Verificación: `CHECK (sexo IN ('H', 'M', 'X'))`
- Relación «adscribe»: `FOREIGN KEY (id_area) REFERENCES area(id_area) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «emplea»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «es jefe de»: `FOREIGN KEY (id_jefe) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «ocupa»: `FOREIGN KEY (id_puesto) REFERENCES puesto(id_puesto) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «cubre»: `FOREIGN KEY (id_turno) REFERENCES turno(id_turno) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (curp)`
- Único: `UNIQUE (nss)`
- Único: `UNIQUE (rfc)`
- Único: `UNIQUE (id_empresa, numero_empleado)`
- Disparador `tg_auditoria_empleado` → función `registrar_auditoria()`

### 4.7 `historial_salario`

Cada cambio de salario es un renglón nuevo: nunca se sobrescribe  
*Renglones en la base de demostración: 71*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_historial` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `vigente_desde` | DATE |  | no |  |  |
| `salario_diario` | NUMERIC(10,2) |  | no |  |  |
| `sdi` | NUMERIC(10,2) |  | no |  |  |
| `motivo` | VARCHAR(40) |  | no |  |  |
| `registrado_por` | INTEGER |  | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (sdi >= salario_diario)`
- Verificación: `CHECK (salario_diario > 0)`
- Relación «percibe»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empleado, vigente_desde)`
- Disparador `tg_auditoria_salario` → función `registrar_auditoria()`

# 5. Área Prestaciones

La política de prestaciones de la empresa y sus excepciones por puesto y por empleado.

| Tabla | Descripción | Columnas |
|---|---|---|
| `prestacion` | Política de prestaciones de la empresa: las de ley no pueden bajar del mínimo | 8 |
| `prestacion_empleado` | N:M prestación-empleado: excepción individual (gana sobre la del puesto) | 4 |
| `prestacion_puesto` | N:M prestación-puesto: valor distinto al de la política para un puesto | 3 |

### 5.1 `prestacion`

Política de prestaciones de la empresa: las de ley no pueden bajar del mínimo  
*Renglones en la base de demostración: 9*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_prestacion` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `clave` | VARCHAR(20) |  | no |  |  |
| `nombre` | VARCHAR(80) |  | no |  |  |
| `unidad` | VARCHAR(10) |  | no |  |  |
| `valor_empresa` | NUMERIC(10,2) |  | no |  |  |
| `minimo_de_ley` | NUMERIC(10,2) |  | sí |  | NULL = no es de ley |
| `clave_concepto` | VARCHAR(20) | FK | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((minimo_de_ley IS NULL) OR (valor_empresa >= minimo_de_ley))`
- Verificación: `CHECK (unidad IN ('DIAS', 'PORCENTAJE', 'MONTO'))`
- Verificación: `CHECK (valor_empresa >= 0)`
- Relación «se paga como»: `FOREIGN KEY (clave_concepto) REFERENCES concepto(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «otorga»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empresa, clave)`
- Disparador `tg_auditoria_prestacion` → función `registrar_auditoria()`

### 5.2 `prestacion_empleado`

N:M prestación-empleado: excepción individual (gana sobre la del puesto)  
*Renglones en la base de demostración: 1*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_prestacion` | INTEGER | PK FK | no |  |  |
| `id_empleado` | INTEGER | PK FK | no |  |  |
| `valor` | NUMERIC(10,2) |  | no |  |  |
| `vigente_desde` | DATE |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (valor >= 0)`
- Relación «goza»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «se personaliza en»: `FOREIGN KEY (id_prestacion) REFERENCES prestacion(id_prestacion) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

### 5.3 `prestacion_puesto`

N:M prestación-puesto: valor distinto al de la política para un puesto  
*Renglones en la base de demostración: 7*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_prestacion` | INTEGER | PK FK | no |  |  |
| `id_puesto` | INTEGER | PK FK | no |  |  |
| `valor` | NUMERIC(10,2) |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (valor >= 0)`
- Relación «se ajusta en»: `FOREIGN KEY (id_prestacion) REFERENCES prestacion(id_prestacion) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «recibe»: `FOREIGN KEY (id_puesto) REFERENCES puesto(id_puesto) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

# 6. Área Asistencia

El registro electrónico de jornada y las incidencias que cambian el pago.

| Tabla | Descripción | Columnas |
|---|---|---|
| `incidencia` | Hecho del periodo que cambia el pago; la captura el supervisor y la aprueba RH | 15 |
| `registro_jornada` | Registro electrónico de entrada y salida (art. 132-XXXIV LFT, obligatorio desde 2027) | 6 |
| `tipo_incidencia` | Catálogo de incidencias y su efecto en el pago | 5 |

### 6.1 `incidencia`

Hecho del periodo que cambia el pago; la captura el supervisor y la aprueba RH  
*Renglones en la base de demostración: 19*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_incidencia` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `clave_tipo` | VARCHAR(20) | FK | no |  |  |
| `fecha` | DATE |  | no |  |  |
| `cantidad` | NUMERIC(6,2) |  | no |  |  |
| `monto` | NUMERIC(10,2) |  | sí |  |  |
| `folio_imss` | VARCHAR(12) |  | sí |  |  |
| `tipo_incapacidad` | CHAR(2) |  | sí |  |  |
| `descripcion` | VARCHAR(300) |  | sí |  |  |
| `estado` | VARCHAR(9) |  | no | 'CAPTURADA' |  |
| `capturada_por` | INTEGER |  | no |  |  |
| `capturada_en` | TIMESTAMP |  | no | now() |  |
| `revisada_por` | INTEGER |  | sí |  |  |
| `comentario` | VARCHAR(300) |  | sí |  |  |
| `id_periodo` | INTEGER | FK | sí |  | en qué nómina se aplicó |

**Reglas que impone la base:**

- Verificación: `CHECK (cantidad > 0)`
- Verificación: `CHECK ((estado = 'CAPTURADA') = (revisada_por IS NULL))`
- Verificación: `CHECK ((estado <> 'RECHAZADA') OR (comentario IS NOT NULL))`
- Verificación: `CHECK ((revisada_por IS NULL) OR (revisada_por <> capturada_por))`
- Verificación: `CHECK (estado IN ('CAPTURADA', 'APROBADA', 'RECHAZADA'))`
- Verificación: `CHECK (monto >= 0)`
- Verificación: `CHECK (tipo_incapacidad IN ('01', '02', '03', '04'))`
- Relación «presenta»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «se aplica en»: `FOREIGN KEY (id_periodo) REFERENCES periodo(id_periodo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «clasifica»: `FOREIGN KEY (clave_tipo) REFERENCES tipo_incidencia(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

### 6.2 `registro_jornada`

Registro electrónico de entrada y salida (art. 132-XXXIV LFT, obligatorio desde 2027)  
*Renglones en la base de demostración: 206*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_registro` | BIGINT | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `fecha` | DATE |  | no |  |  |
| `entrada` | TIMESTAMP |  | no |  |  |
| `salida` | TIMESTAMP |  | sí |  |  |
| `origen` | VARCHAR(8) |  | no | 'CHECADOR' |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((salida IS NULL) OR (salida > entrada))`
- Verificación: `CHECK ((salida IS NULL) OR ((salida - entrada) <= '16:00:00'))`
- Verificación: `CHECK (origen IN ('CHECADOR', 'MANUAL'))`
- Relación «checa»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empleado, entrada)`

### 6.3 `tipo_incidencia`

Catálogo de incidencias y su efecto en el pago  
*Renglones en la base de demostración: 11*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `clave` | VARCHAR(20) | PK | no |  |  |
| `nombre` | VARCHAR(60) |  | no |  |  |
| `efecto` | VARCHAR(14) |  | no |  |  |
| `unidad` | VARCHAR(5) |  | no |  |  |
| `requiere_folio` | BOOLEAN |  | no | false |  |

**Reglas que impone la base:**

- Verificación: `CHECK (efecto IN ('DESCUENTA_DIA', 'PAGA_ADICIONAL', 'INFORMATIVA', 'COBRO'))`
- Verificación: `CHECK (unidad IN ('DIAS', 'HORAS', 'PESOS', 'VECES'))`

# 7. Área Nómina

Periodos, recibos y sus conceptos, y la dispersión bancaria.

| Tabla | Descripción | Columnas |
|---|---|---|
| `concepto` | Catálogo de conceptos del recibo con su clave del SAT; PATRONAL = costo que no ve el trabajador | 5 |
| `dispersion` | Archivo de pago para un banco (o listado de efectivo) de un periodo | 7 |
| `periodo` | Periodo de pago; su estado sigue la máquina de estados del diagrama de estados | 17 |
| `recibo` | Entidad asociativa periodo-empleado: lo que se le paga a un trabajador en un periodo | 13 |
| `recibo_concepto` | N:M recibo-concepto: cada renglón del recibo con su parte gravada, exenta y su fórmula | 6 |

### 7.1 `concepto`

Catálogo de conceptos del recibo con su clave del SAT; PATRONAL = costo que no ve el trabajador  
*Renglones en la base de demostración: 29*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `clave` | VARCHAR(20) | PK | no |  |  |
| `nombre` | VARCHAR(80) |  | no |  |  |
| `tipo` | VARCHAR(10) |  | no |  |  |
| `clave_sat` | CHAR(3) |  | sí |  | c_TipoPercepcion / c_TipoDeduccion / c_TipoOtroPago |
| `orden_prelacion` | SMALLINT |  | sí |  | solo deducciones: quién cobra primero |

**Reglas que impone la base:**

- Verificación: `CHECK ((tipo = 'PATRONAL') OR (clave_sat IS NOT NULL))`
- Verificación: `CHECK ((tipo = 'DEDUCCION') = (orden_prelacion IS NOT NULL))`
- Verificación: `CHECK (tipo IN ('PERCEPCION', 'DEDUCCION', 'OTRO_PAGO', 'PATRONAL'))`

### 7.2 `dispersion`

Archivo de pago para un banco (o listado de efectivo) de un periodo  
*Renglones en la base de demostración: 12*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_dispersion` | INTEGER | PK | no |  |  |
| `id_periodo` | INTEGER | FK | no |  |  |
| `clave_banco` | CHAR(3) | FK | sí |  | NULL = listado de pago en efectivo |
| `numero_registros` | INTEGER |  | no |  |  |
| `importe_total` | NUMERIC(14,2) |  | no |  |  |
| `id_archivo` | BIGINT | FK | no |  |  |
| `generada_en` | TIMESTAMP |  | no | now() |  |

**Reglas que impone la base:**

- Verificación: `CHECK (importe_total > 0)`
- Verificación: `CHECK (numero_registros > 0)`
- Relación «se guarda en»: `FOREIGN KEY (id_archivo) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «se envía a»: `FOREIGN KEY (clave_banco) REFERENCES banco(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «paga con»: `FOREIGN KEY (id_periodo) REFERENCES periodo(id_periodo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_archivo)`
- Único: `UNIQUE (id_periodo, clave_banco)`

### 7.3 `periodo`

Periodo de pago; su estado sigue la máquina de estados del diagrama de estados  
*Renglones en la base de demostración: 3*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_periodo` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `tipo_nomina` | CHAR(1) |  | no | 'O'::bpchar |  |
| `clase_extraordinaria` | VARCHAR(10) |  | sí |  |  |
| `monto_ptu` | NUMERIC(14,2) |  | sí |  | lo que la empresa reparte (10 % de su utilidad) |
| `periodicidad_pago` | CHAR(2) |  | no |  | 99 = otra |
| `anio` | SMALLINT | FK | no |  |  |
| `numero` | SMALLINT |  | no |  |  |
| `fecha_inicio` | DATE |  | no |  |  |
| `fecha_fin` | DATE |  | no |  |  |
| `fecha_pago` | DATE |  | no |  |  |
| `dias_pago` | NUMERIC(5,1) |  | no |  |  |
| `estado` | VARCHAR(16) |  | no | 'ABIERTO' |  |
| `autorizado_por` | INTEGER |  | sí |  |  |
| `autorizado_en` | TIMESTAMP |  | sí |  |  |
| `motivo_rechazo` | VARCHAR(300) |  | sí |  |  |
| `calculado_con` | VARCHAR(200) |  | sí |  | RNF-11: versión del motor y parámetros usados |

**Reglas que impone la base:**

- Verificación: `CHECK (fecha_fin >= fecha_inicio)`
- Verificación: `CHECK (estado IN ('AUTORIZADO', 'PAGADO', 'TIMBRADO', 'CERRADO') = (autorizado_en IS NOT NULL))`
- Verificación: `CHECK ((tipo_nomina = 'O') = (clase_extraordinaria IS NULL))`
- Verificación: `CHECK ((tipo_nomina = 'E') = (periodicidad_pago = '99'))`
- Verificación: `CHECK ((tipo_nomina = 'E') OR dias_pago IN (7, 15))`
- Verificación: `CHECK ((clase_extraordinaria = 'PTU') = (monto_ptu IS NOT NULL))`
- Verificación: `CHECK (clase_extraordinaria IN ('AGUINALDO', 'PTU'))`
- Verificación: `CHECK (dias_pago > 0)`
- Verificación: `CHECK (estado IN ('ABIERTO', 'CALCULADO', 'EN_AUTORIZACION', 'RECHAZADO', 'AUTORIZADO', 'PAGADO', 'TIMBRADO', 'CERRADO'))`
- Verificación: `CHECK (monto_ptu > 0)`
- Verificación: `CHECK ((numero >= 1) AND (numero <= 53))`
- Verificación: `CHECK (periodicidad_pago IN ('02', '04', '99'))`
- Verificación: `CHECK (tipo_nomina IN ('O', 'E'))`
- Relación «abre»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «se calcula con»: `FOREIGN KEY (anio) REFERENCES parametro_anual(anio) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empresa, periodicidad_pago, anio, numero)`
- Disparador `tg_auditoria_periodo` → función `registrar_auditoria()`
- Disparador `tg_transicion_periodo` → función `validar_transicion_periodo()`

### 7.4 `recibo`

Entidad asociativa periodo-empleado: lo que se le paga a un trabajador en un periodo  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_recibo` | INTEGER | PK | no |  |  |
| `id_periodo` | INTEGER | FK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `dias_pagados` | NUMERIC(4,1) |  | no |  |  |
| `salario_diario` | NUMERIC(10,2) |  | no |  |  |
| `sdi` | NUMERIC(10,2) |  | no |  |  |
| `sbc` | NUMERIC(10,2) |  | no |  |  |
| `total_percepciones` | NUMERIC(12,2) |  | no |  |  |
| `total_deducciones` | NUMERIC(12,2) |  | no |  |  |
| `total_otros_pagos` | NUMERIC(12,2) |  | no | 0 |  |
| `neto` | NUMERIC(12,2) |  | no |  | RN-16: nunca negativo |
| `costo_patronal` | NUMERIC(12,2) |  | no |  |  |
| `calculado_en` | TIMESTAMP |  | no | now() |  |

**Reglas que impone la base:**

- Verificación: `CHECK (neto = ((total_percepciones + total_otros_pagos) - total_deducciones))`
- Verificación: `CHECK (costo_patronal >= 0)`
- Verificación: `CHECK (dias_pagados >= 0)`
- Verificación: `CHECK (neto >= 0)`
- Verificación: `CHECK (total_deducciones >= 0)`
- Verificación: `CHECK (total_percepciones >= 0)`
- Relación «cobra»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «incluye»: `FOREIGN KEY (id_periodo) REFERENCES periodo(id_periodo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_periodo, id_empleado)`
- Disparador `tg_recibo_periodo_cerrado` → función `proteger_periodo_cerrado()`

### 7.5 `recibo_concepto`

N:M recibo-concepto: cada renglón del recibo con su parte gravada, exenta y su fórmula  
*Renglones en la base de demostración: 475*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_recibo` | INTEGER | PK FK | no |  |  |
| `clave_concepto` | VARCHAR(20) | PK FK | no |  |  |
| `importe_gravado` | NUMERIC(12,2) |  | no | 0 |  |
| `importe_exento` | NUMERIC(12,2) |  | no | 0 |  |
| `cantidad` | NUMERIC(8,2) |  | sí |  |  |
| `detalle` | TEXT |  | no |  | la fórmula con números: trazabilidad del cálculo (RF-CAL-09) |

**Reglas que impone la base:**

- Verificación: `CHECK (importe_exento >= 0)`
- Verificación: `CHECK (importe_gravado >= 0)`
- Relación «aparece en»: `FOREIGN KEY (clave_concepto) REFERENCES concepto(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «desglosa»: `FOREIGN KEY (id_recibo) REFERENCES recibo(id_recibo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

# 8. Área Fiscal

Los comprobantes fiscales (CFDI) y los correos enviados al trabajador.

| Tabla | Descripción | Columnas |
|---|---|---|
| `cfdi` | Comprobante fiscal del recibo; 1:1 con su XML y su PDF en el almacén | 16 |
| `correo` | Correo enviado al trabajador (con su copia .eml en el almacén) | 11 |

### 8.1 `cfdi`

Comprobante fiscal del recibo; 1:1 con su XML y su PDF en el almacén  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_cfdi` | INTEGER | PK | no |  |  |
| `id_recibo` | INTEGER | FK | no |  |  |
| `serie` | VARCHAR(10) |  | no | 'NOM' |  |
| `folio` | INTEGER |  | no |  |  |
| `uuid` | UUID |  | sí |  |  |
| `fecha_emision` | TIMESTAMP |  | no |  |  |
| `fecha_timbrado` | TIMESTAMP |  | sí |  |  |
| `numero_certificado` | CHAR(20) |  | no |  |  |
| `numero_certificado_sat` | CHAR(20) |  | sí |  |  |
| `estado` | VARCHAR(10) |  | no |  |  |
| `codigo_error` | VARCHAR(10) |  | sí |  |  |
| `mensaje_error` | VARCHAR(400) |  | sí |  |  |
| `motivo_cancelacion` | CHAR(2) |  | sí |  |  |
| `id_cfdi_sustituto` | INTEGER | FK | sí |  |  |
| `id_archivo_xml` | BIGINT | FK | sí |  |  |
| `id_archivo_pdf` | BIGINT | FK | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (estado IN ('TIMBRADO', 'CANCELADO') = (uuid IS NOT NULL))`
- Verificación: `CHECK ((estado = 'RECHAZADO') = (codigo_error IS NOT NULL))`
- Verificación: `CHECK ((estado = 'CANCELADO') = (motivo_cancelacion IS NOT NULL))`
- Verificación: `CHECK ((motivo_cancelacion IS DISTINCT FROM '01') OR (id_cfdi_sustituto IS NOT NULL))`
- Verificación: `CHECK (estado IN ('SELLADO', 'TIMBRADO', 'RECHAZADO', 'CANCELADO'))`
- Verificación: `CHECK (motivo_cancelacion IN ('01', '02', '03', '04'))`
- Relación «se imprime en»: `FOREIGN KEY (id_archivo_pdf) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «ampara»: `FOREIGN KEY (id_recibo) REFERENCES recibo(id_recibo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «sustituye a»: `FOREIGN KEY (id_cfdi_sustituto) REFERENCES cfdi(id_cfdi) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «se guarda en»: `FOREIGN KEY (id_archivo_xml) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_archivo_pdf)`
- Único: `UNIQUE (id_archivo_xml)`
- Único: `UNIQUE (id_cfdi_sustituto)`
- Único: `UNIQUE (uuid)`
- Único: `UNIQUE (serie, folio)`
- Índice único parcial: `btree (id_recibo) WHERE ((estado)::text = ANY ((ARRAY['SELLADO'::character varying, 'TIMBRADO'::character varying])::text[]))`

### 8.2 `correo`

Correo enviado al trabajador (con su copia .eml en el almacén)  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_correo` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `id_cfdi` | INTEGER | FK | sí |  | NULL = correo que no lleva recibo (forma de pago) |
| `proposito` | VARCHAR(16) |  | no |  |  |
| `destinatario` | VARCHAR(120) |  | no |  |  |
| `asunto` | VARCHAR(200) |  | no |  |  |
| `enviado_en` | TIMESTAMP |  | no | now() |  |
| `estado` | VARCHAR(7) |  | no |  |  |
| `modo` | VARCHAR(6) |  | no | 'PRUEBA' |  |
| `entregado_a` | VARCHAR(120) |  | sí |  | a dónde llegó de verdad (puede estar redirigido) |
| `id_archivo_eml` | BIGINT | FK | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((proposito <> 'RECIBO') OR (id_cfdi IS NOT NULL))`
- Verificación: `CHECK (estado IN ('ENVIADO', 'ERROR'))`
- Verificación: `CHECK (modo IN ('REAL', 'PRUEBA'))`
- Verificación: `CHECK (proposito IN ('RECIBO', 'AVISO'))`
- Relación «se guarda en»: `FOREIGN KEY (id_archivo_eml) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «entrega»: `FOREIGN KEY (id_cfdi) REFERENCES cfdi(id_cfdi) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «notifica a»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_archivo_eml)`

# 9. Área Auditoría

La bitácora de cambios que escriben los disparadores.

| Tabla | Descripción | Columnas |
|---|---|---|
| `bitacora_auditoria` | Quién cambió qué y cuándo en las tablas sensibles; la llenan triggers | 10 |

### 9.1 `bitacora_auditoria`

Quién cambió qué y cuándo en las tablas sensibles; la llenan triggers  
*Renglones en la base de demostración: 322*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_bitacora` | BIGINT | PK | no |  |  |
| `tabla` | VARCHAR(40) |  | no |  |  |
| `id_registro` | VARCHAR(40) |  | no |  |  |
| `accion` | VARCHAR(6) |  | no |  |  |
| `campos_cambiados` | TEXT[] |  | sí |  |  |
| `antes` | JSONB |  | sí |  |  |
| `despues` | JSONB |  | sí |  |  |
| `id_usuario_app` | INTEGER |  | sí |  |  |
| `usuario_bd` | VARCHAR(63) |  | no | SESSION_USER |  |
| `fecha` | TIMESTAMP |  | no | now() |  |

**Reglas que impone la base:**

- Verificación: `CHECK (accion IN ('ALTA', 'CAMBIO', 'BAJA'))`

# 10. Área Acceso

Base aparte nomina_acceso: usuarios, roles, permisos y bitácora de accesos.

| Tabla | Descripción | Columnas |
|---|---|---|
| `codigo_recuperacion` | Código de un solo uso para restablecer la contraseña (solo su hash) | 7 |
| `intento_acceso` | Bitácora de cada intento de entrar, bueno o malo | 6 |
| `permiso` | Acción que se puede hacer en el sistema | 3 |
| `rol` | Rol de trabajo; agrupa permisos | 3 |
| `rol_permiso` | N:M rol-permiso | 2 |
| `usuario` | Persona que entra al sistema; solo se guarda el hash de su contraseña | 13 |

### 10.1 `codigo_recuperacion`

Código de un solo uso para restablecer la contraseña (solo su hash)  
*Renglones en la base de demostración: 0*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_codigo` | BIGINT | PK | no |  |  |
| `id_usuario` | INTEGER | FK | no |  |  |
| `hash_codigo` | VARCHAR(255) |  | no |  |  |
| `creado_en` | TIMESTAMP |  | no | now() |  |
| `vence_en` | TIMESTAMP |  | no |  |  |
| `intentos` | SMALLINT |  | no | 0 |  |
| `usado` | BOOLEAN |  | no | false |  |

**Reglas que impone la base:**

- Verificación: `CHECK (vence_en > creado_en)`
- Verificación: `CHECK (hash_codigo ~~ '$argon2id$%')`
- Verificación: `CHECK (intentos >= 0)`
- Relación «solicita»: `FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario) ON DELETE CASCADE` (al borrar el padre: CASCADE)

### 10.2 `intento_acceso`

Bitácora de cada intento de entrar, bueno o malo  
*Renglones en la base de demostración: 50*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_intento` | BIGINT | PK | no |  |  |
| `correo_intentado` | VARCHAR(120) |  | no |  |  |
| `exito` | BOOLEAN |  | no |  |  |
| `motivo` | VARCHAR(40) |  | no |  |  |
| `fecha` | TIMESTAMP |  | no | now() |  |
| `id_usuario` | INTEGER | FK | sí |  | NULL si el correo no existe |

**Reglas que impone la base:**

- Relación «registra»: `FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario) ON DELETE SET NULL` (al borrar el padre: SET NULL)

### 10.3 `permiso`

Acción que se puede hacer en el sistema  
*Renglones en la base de demostración: 13*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `clave` | VARCHAR(30) | PK | no |  |  |
| `modulo` | VARCHAR(20) |  | no |  |  |
| `descripcion` | VARCHAR(200) |  | no |  |  |

### 10.4 `rol`

Rol de trabajo; agrupa permisos  
*Renglones en la base de demostración: 7*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_rol` | SMALLINT | PK | no |  |  |
| `nombre` | VARCHAR(20) |  | no |  |  |
| `descripcion` | VARCHAR(200) |  | no |  |  |

**Reglas que impone la base:**

- Único: `UNIQUE (nombre)`

### 10.5 `rol_permiso`

N:M rol-permiso  
*Renglones en la base de demostración: 18*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_rol` | SMALLINT | PK FK | no |  |  |
| `clave_permiso` | VARCHAR(30) | PK FK | no |  |  |

**Reglas que impone la base:**

- Relación «se concede en»: `FOREIGN KEY (clave_permiso) REFERENCES permiso(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «concede»: `FOREIGN KEY (id_rol) REFERENCES rol(id_rol) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

### 10.6 `usuario`

Persona que entra al sistema; solo se guarda el hash de su contraseña  
*Renglones en la base de demostración: 11*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_usuario` | INTEGER | PK | no |  |  |
| `correo` | VARCHAR(120) |  | no |  |  |
| `nombre` | VARCHAR(120) |  | no |  |  |
| `hash_contrasena` | VARCHAR(255) |  | no |  |  |
| `id_rol` | SMALLINT | FK | no |  |  |
| `id_empresa` | INTEGER |  | sí |  | empresa de la base nomina (NULL = proveedor). Sin FK: otra base. |
| `id_empleado` | INTEGER |  | sí |  | si el usuario es también trabajador (rol EMPLEADO). Sin FK: otra base. |
| `activo` | BOOLEAN |  | no | true |  |
| `debe_cambiar_contrasena` | BOOLEAN |  | no | true |  |
| `intentos_fallidos` | SMALLINT |  | no | 0 |  |
| `bloqueado_hasta` | TIMESTAMP |  | sí |  |  |
| `creado_en` | TIMESTAMP |  | no | now() |  |
| `ultimo_acceso` | TIMESTAMP |  | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (correo ~~ '%_@_%.__%')`
- Verificación: `CHECK (hash_contrasena ~~ '$argon2id$%')`
- Verificación: `CHECK (intentos_fallidos >= 0)`
- Relación «desempeña»: `FOREIGN KEY (id_rol) REFERENCES rol(id_rol) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (correo)`
