-- ==========================================================================
-- raya_logico · script para Apache Hive 3
-- Generado por brModelo (edición CASE) desde el modelo lógico.
-- ==========================================================================
-- REVISAR antes de ejecutar:
--   * Hive no hace cumplir llaves, NOT NULL, DEFAULT ni CHECK: las llaves van como DISABLE NOVALIDATE (informativas) y lo demás se omite.
--   * Apache Hive 3 no tiene columnas de identidad: el valor de area.id_area lo asigna una secuencia o la carga.
--   * Apache Hive 3 no tiene columnas de identidad: el valor de puesto.id_puesto lo asigna una secuencia o la carga.
--   * Apache Hive 3 no tiene columnas de identidad: el valor de empleado.id_empleado lo asigna una secuencia o la carga.
--   * Apache Hive 3 no tiene columnas de identidad: el valor de usuario.id_usuario lo asigna una secuencia o la carga.
--   * Apache Hive 3 no tiene columnas de identidad: el valor de periodo.id_periodo lo asigna una secuencia o la carga.
--   * Apache Hive 3 no tiene columnas de identidad: el valor de incidencia.id_incidencia lo asigna una secuencia o la carga.
--   * Apache Hive 3 no tiene columnas de identidad: el valor de recibo.id_recibo lo asigna una secuencia o la carga.
--   * Apache Hive 3 no tiene tipo UUID: se guarda como texto de 36 caracteres.
--   * Apache Hive 3 no tiene columnas de identidad: el valor de descuento.id_descuento lo asigna una secuencia o la carga.
--   * Apache Hive 3 no tiene columnas de identidad: el valor de bitacora.id_bitacora lo asigna una secuencia o la carga.

CREATE TABLE area (
    id_area INT,
    nombre VARCHAR(60),
    CONSTRAINT pk_area PRIMARY KEY (id_area) DISABLE NOVALIDATE
) STORED AS ORC;

CREATE TABLE puesto (
    id_puesto INT,
    nombre VARCHAR(60),
    salario_minimo DECIMAL(10,2),
    salario_maximo DECIMAL(10,2),
    CONSTRAINT pk_puesto PRIMARY KEY (id_puesto) DISABLE NOVALIDATE
) STORED AS ORC;

CREATE TABLE empleado (
    id_empleado INT,
    numero_empleado VARCHAR(6),
    nombre VARCHAR(60),
    apellidos VARCHAR(80),
    rfc CHAR(13),
    curp CHAR(18),
    nss CHAR(11),
    correo VARCHAR(120),
    fecha_ingreso DATE,
    salario_diario DECIMAL(10,2),
    sindicalizado BOOLEAN,
    forma_pago VARCHAR(13),
    clabe CHAR(18),
    estatus VARCHAR(6),
    fecha_baja DATE,
    id_jefe INT,
    id_area INT,
    id_puesto INT,
    CONSTRAINT pk_empleado PRIMARY KEY (id_empleado) DISABLE NOVALIDATE
) STORED AS ORC;

CREATE TABLE usuario (
    id_usuario INT,
    correo VARCHAR(120),
    nombre VARCHAR(120),
    hash_contrasena VARCHAR(255),
    rol VARCHAR(10),
    activo BOOLEAN,
    intentos_fallidos SMALLINT,
    bloqueado_hasta TIMESTAMP,
    hash_codigo VARCHAR(255),
    codigo_vence_en TIMESTAMP,
    id_empleado INT,
    CONSTRAINT pk_usuario PRIMARY KEY (id_usuario) DISABLE NOVALIDATE
) STORED AS ORC;

CREATE TABLE periodo (
    id_periodo INT,
    anio SMALLINT,
    numero SMALLINT,
    fecha_inicio DATE,
    fecha_fin DATE,
    fecha_pago DATE,
    estado VARCHAR(10),
    autorizado_en TIMESTAMP,
    motivo_rechazo VARCHAR(300),
    id_usuario INT,
    CONSTRAINT pk_periodo PRIMARY KEY (id_periodo) DISABLE NOVALIDATE
) STORED AS ORC;

CREATE TABLE incidencia (
    id_incidencia INT,
    tipo VARCHAR(11),
    cantidad DECIMAL(5,2),
    estado VARCHAR(9),
    comentario VARCHAR(300),
    capturada_en TIMESTAMP,
    id_usuario_captura INT,
    id_usuario_revisa INT,
    id_empleado INT,
    id_periodo INT,
    CONSTRAINT pk_incidencia PRIMARY KEY (id_incidencia) DISABLE NOVALIDATE
) STORED AS ORC;

CREATE TABLE recibo (
    id_recibo INT,
    dias_pagados DECIMAL(7,4),
    salario_diario DECIMAL(10,2),
    sbc DECIMAL(10,2),
    total_percepciones DECIMAL(12,2),
    total_deducciones DECIMAL(12,2),
    neto DECIMAL(12,2),
    uuid_timbre STRING,
    timbrado_en TIMESTAMP,
    id_empleado INT,
    id_periodo INT,
    CONSTRAINT pk_recibo PRIMARY KEY (id_recibo) DISABLE NOVALIDATE
) STORED AS ORC;

CREATE TABLE descuento (
    id_descuento INT,
    tipo VARCHAR(9),
    monto_semanal DECIMAL(10,2),
    monto_total DECIMAL(12,2),
    fecha_inicio DATE,
    activo BOOLEAN,
    id_empleado INT,
    CONSTRAINT pk_descuento PRIMARY KEY (id_descuento) DISABLE NOVALIDATE
) STORED AS ORC;

CREATE TABLE concepto (
    clave VARCHAR(20),
    nombre VARCHAR(60),
    tipo VARCHAR(10),
    clave_sat CHAR(3),
    CONSTRAINT pk_concepto PRIMARY KEY (clave) DISABLE NOVALIDATE
) STORED AS ORC;

CREATE TABLE desglose (
    id_recibo INT,
    clave_concepto VARCHAR(20),
    importe DECIMAL(12,2),
    importe_exento DECIMAL(12,2),
    detalle STRING,
    id_descuento INT,
    CONSTRAINT pk_desglose PRIMARY KEY (id_recibo, clave_concepto) DISABLE NOVALIDATE
) STORED AS ORC;

CREATE TABLE bitacora (
    id_bitacora BIGINT,
    tabla VARCHAR(40),
    id_registro VARCHAR(40),
    accion VARCHAR(6),
    antes STRING,
    despues STRING,
    id_usuario_app INT,
    usuario_bd VARCHAR(63),
    fecha TIMESTAMP,
    CONSTRAINT pk_bitacora PRIMARY KEY (id_bitacora) DISABLE NOVALIDATE
) STORED AS ORC;

-- Llaves foráneas (al final para no depender del orden de las tablas)
ALTER TABLE usuario ADD CONSTRAINT fk_usuario_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) DISABLE NOVALIDATE;
ALTER TABLE periodo ADD CONSTRAINT fk_periodo_id_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario) DISABLE NOVALIDATE;
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_jefe FOREIGN KEY (id_jefe) REFERENCES empleado (id_empleado) DISABLE NOVALIDATE;
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_area FOREIGN KEY (id_area) REFERENCES area (id_area) DISABLE NOVALIDATE;
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_puesto FOREIGN KEY (id_puesto) REFERENCES puesto (id_puesto) DISABLE NOVALIDATE;
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_usuario_captura FOREIGN KEY (id_usuario_captura) REFERENCES usuario (id_usuario) DISABLE NOVALIDATE;
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_usuario_revisa FOREIGN KEY (id_usuario_revisa) REFERENCES usuario (id_usuario) DISABLE NOVALIDATE;
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) DISABLE NOVALIDATE;
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_periodo FOREIGN KEY (id_periodo) REFERENCES periodo (id_periodo) DISABLE NOVALIDATE;
ALTER TABLE recibo ADD CONSTRAINT fk_recibo_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) DISABLE NOVALIDATE;
ALTER TABLE recibo ADD CONSTRAINT fk_recibo_id_periodo FOREIGN KEY (id_periodo) REFERENCES periodo (id_periodo) DISABLE NOVALIDATE;
ALTER TABLE descuento ADD CONSTRAINT fk_descuento_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) DISABLE NOVALIDATE;
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_id_descuento FOREIGN KEY (id_descuento) REFERENCES descuento (id_descuento) DISABLE NOVALIDATE;
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_clave_concepto FOREIGN KEY (clave_concepto) REFERENCES concepto (clave) DISABLE NOVALIDATE;
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_id_recibo FOREIGN KEY (id_recibo) REFERENCES recibo (id_recibo) DISABLE NOVALIDATE;
