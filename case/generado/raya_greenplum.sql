-- ==========================================================================
-- raya_logico · script para Greenplum 6
-- Generado por brModelo (edición CASE) desde el modelo lógico.
-- ==========================================================================
-- REVISAR antes de ejecutar:
--   * Greenplum acepta las llaves foráneas pero no las hace cumplir: la integridad la cuida la carga.
--   * Las tablas con UNIQUE además de la llave se reparten como REPLICATED (Greenplum exige que la UNIQUE incluya la llave de distribución).

CREATE TABLE area (
    id_area SERIAL NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    CONSTRAINT pk_area PRIMARY KEY (id_area)
) DISTRIBUTED BY (id_area);

CREATE TABLE puesto (
    id_puesto SERIAL NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    salario_minimo NUMERIC(10,2) NOT NULL,
    salario_maximo NUMERIC(10,2) NOT NULL,
    CONSTRAINT pk_puesto PRIMARY KEY (id_puesto)
) DISTRIBUTED BY (id_puesto);

CREATE TABLE empleado (
    id_empleado SERIAL NOT NULL,
    numero_empleado VARCHAR(6) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    apellidos VARCHAR(80) NOT NULL,
    rfc CHAR(13) NOT NULL,
    curp CHAR(18) NOT NULL,
    nss CHAR(11) NOT NULL,
    correo VARCHAR(120) NOT NULL,
    fecha_ingreso DATE NOT NULL,
    salario_diario NUMERIC(10,2) NOT NULL,
    sindicalizado BOOLEAN NOT NULL,
    forma_pago VARCHAR(13) NOT NULL,
    clabe CHAR(18),
    estatus VARCHAR(6) NOT NULL,
    fecha_baja DATE,
    id_jefe INTEGER,
    id_area INTEGER NOT NULL,
    id_puesto INTEGER NOT NULL,
    CONSTRAINT pk_empleado PRIMARY KEY (id_empleado)
) DISTRIBUTED BY (id_empleado);

CREATE TABLE usuario (
    id_usuario SERIAL NOT NULL,
    correo VARCHAR(120) NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    hash_contrasena VARCHAR(255) NOT NULL,
    rol VARCHAR(10) NOT NULL,
    activo BOOLEAN NOT NULL,
    intentos_fallidos SMALLINT NOT NULL,
    bloqueado_hasta TIMESTAMP,
    hash_codigo VARCHAR(255),
    codigo_vence_en TIMESTAMP,
    id_empleado INTEGER,
    CONSTRAINT pk_usuario PRIMARY KEY (id_usuario)
) DISTRIBUTED BY (id_usuario);

CREATE TABLE periodo (
    id_periodo SERIAL NOT NULL,
    anio SMALLINT NOT NULL,
    numero SMALLINT NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    fecha_pago DATE NOT NULL,
    estado VARCHAR(10) NOT NULL,
    autorizado_en TIMESTAMP,
    motivo_rechazo VARCHAR(300),
    id_usuario INTEGER,
    CONSTRAINT pk_periodo PRIMARY KEY (id_periodo)
) DISTRIBUTED BY (id_periodo);

CREATE TABLE incidencia (
    id_incidencia SERIAL NOT NULL,
    tipo VARCHAR(11) NOT NULL,
    cantidad NUMERIC(5,2) NOT NULL,
    estado VARCHAR(9) NOT NULL,
    comentario VARCHAR(300),
    capturada_en TIMESTAMP NOT NULL,
    id_usuario_captura INTEGER NOT NULL,
    id_usuario_revisa INTEGER,
    id_empleado INTEGER NOT NULL,
    id_periodo INTEGER NOT NULL,
    CONSTRAINT pk_incidencia PRIMARY KEY (id_incidencia)
) DISTRIBUTED BY (id_incidencia);

CREATE TABLE recibo (
    id_recibo SERIAL NOT NULL,
    dias_pagados NUMERIC(7,4) NOT NULL,
    salario_diario NUMERIC(10,2) NOT NULL,
    sbc NUMERIC(10,2) NOT NULL,
    total_percepciones NUMERIC(12,2) NOT NULL,
    total_deducciones NUMERIC(12,2) NOT NULL,
    neto NUMERIC(12,2) NOT NULL,
    uuid_timbre UUID,
    timbrado_en TIMESTAMP,
    id_empleado INTEGER NOT NULL,
    id_periodo INTEGER NOT NULL,
    CONSTRAINT pk_recibo PRIMARY KEY (id_recibo)
) DISTRIBUTED BY (id_recibo);

CREATE TABLE descuento (
    id_descuento SERIAL NOT NULL,
    tipo VARCHAR(9) NOT NULL,
    monto_semanal NUMERIC(10,2) NOT NULL,
    monto_total NUMERIC(12,2),
    fecha_inicio DATE NOT NULL,
    activo BOOLEAN NOT NULL,
    id_empleado INTEGER NOT NULL,
    CONSTRAINT pk_descuento PRIMARY KEY (id_descuento)
) DISTRIBUTED BY (id_descuento);

CREATE TABLE concepto (
    clave VARCHAR(20) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    tipo VARCHAR(10) NOT NULL,
    clave_sat CHAR(3) NOT NULL,
    CONSTRAINT pk_concepto PRIMARY KEY (clave)
) DISTRIBUTED BY (clave);

CREATE TABLE desglose (
    id_recibo INTEGER NOT NULL,
    clave_concepto VARCHAR(20) NOT NULL,
    importe NUMERIC(12,2) NOT NULL,
    importe_exento NUMERIC(12,2) NOT NULL,
    detalle TEXT NOT NULL,
    id_descuento INTEGER,
    CONSTRAINT pk_desglose PRIMARY KEY (id_recibo, clave_concepto)
) DISTRIBUTED BY (id_recibo, clave_concepto);

CREATE TABLE bitacora (
    id_bitacora BIGSERIAL NOT NULL,
    tabla VARCHAR(40) NOT NULL,
    id_registro VARCHAR(40) NOT NULL,
    accion VARCHAR(6) NOT NULL,
    antes JSONB,
    despues JSONB,
    id_usuario_app INTEGER,
    usuario_bd VARCHAR(63) NOT NULL,
    fecha TIMESTAMP NOT NULL,
    CONSTRAINT pk_bitacora PRIMARY KEY (id_bitacora)
) DISTRIBUTED BY (id_bitacora);

-- Llaves foráneas (al final para no depender del orden de las tablas)
ALTER TABLE usuario ADD CONSTRAINT fk_usuario_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) ON DELETE SET NULL;
ALTER TABLE periodo ADD CONSTRAINT fk_periodo_id_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario) ON DELETE SET NULL;
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_jefe FOREIGN KEY (id_jefe) REFERENCES empleado (id_empleado);
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_area FOREIGN KEY (id_area) REFERENCES area (id_area) ON DELETE RESTRICT;
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_puesto FOREIGN KEY (id_puesto) REFERENCES puesto (id_puesto) ON DELETE RESTRICT;
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_usuario_captura FOREIGN KEY (id_usuario_captura) REFERENCES usuario (id_usuario) ON DELETE RESTRICT;
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_usuario_revisa FOREIGN KEY (id_usuario_revisa) REFERENCES usuario (id_usuario) ON DELETE SET NULL;
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) ON DELETE RESTRICT;
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_periodo FOREIGN KEY (id_periodo) REFERENCES periodo (id_periodo) ON DELETE RESTRICT;
ALTER TABLE recibo ADD CONSTRAINT fk_recibo_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) ON DELETE RESTRICT;
ALTER TABLE recibo ADD CONSTRAINT fk_recibo_id_periodo FOREIGN KEY (id_periodo) REFERENCES periodo (id_periodo) ON DELETE RESTRICT;
ALTER TABLE descuento ADD CONSTRAINT fk_descuento_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) ON DELETE RESTRICT;
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_id_descuento FOREIGN KEY (id_descuento) REFERENCES descuento (id_descuento) ON DELETE SET NULL;
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_clave_concepto FOREIGN KEY (clave_concepto) REFERENCES concepto (clave);
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_id_recibo FOREIGN KEY (id_recibo) REFERENCES recibo (id_recibo);
