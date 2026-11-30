-- ==========================================================================
-- raya_logico · script para IBM Netezza
-- Generado por brModelo (edición CASE) desde el modelo lógico.
-- ==========================================================================
-- REVISAR antes de ejecutar:
--   * Netezza acepta PRIMARY KEY, UNIQUE y FOREIGN KEY pero no las hace cumplir.
--   * IBM Netezza no tiene columnas de identidad: el valor de area.id_area lo asigna una secuencia o la carga.
--   * IBM Netezza no tiene columnas de identidad: el valor de puesto.id_puesto lo asigna una secuencia o la carga.
--   * IBM Netezza no tiene columnas de identidad: el valor de empleado.id_empleado lo asigna una secuencia o la carga.
--   * IBM Netezza no tiene columnas de identidad: el valor de usuario.id_usuario lo asigna una secuencia o la carga.
--   * IBM Netezza no tiene columnas de identidad: el valor de periodo.id_periodo lo asigna una secuencia o la carga.
--   * IBM Netezza no tiene columnas de identidad: el valor de incidencia.id_incidencia lo asigna una secuencia o la carga.
--   * IBM Netezza no tiene columnas de identidad: el valor de recibo.id_recibo lo asigna una secuencia o la carga.
--   * IBM Netezza no tiene tipo UUID: se guarda como texto de 36 caracteres.
--   * IBM Netezza no tiene columnas de identidad: el valor de descuento.id_descuento lo asigna una secuencia o la carga.
--   * IBM Netezza no tiene columnas de identidad: el valor de bitacora.id_bitacora lo asigna una secuencia o la carga.

CREATE TABLE area (
    id_area INTEGER NOT NULL,
    nombre NVARCHAR(60) NOT NULL,
    CONSTRAINT pk_area PRIMARY KEY (id_area)
) DISTRIBUTE ON (id_area);

CREATE TABLE puesto (
    id_puesto INTEGER NOT NULL,
    nombre NVARCHAR(60) NOT NULL,
    salario_minimo NUMERIC(10,2) NOT NULL,
    salario_maximo NUMERIC(10,2) NOT NULL,
    CONSTRAINT pk_puesto PRIMARY KEY (id_puesto)
) DISTRIBUTE ON (id_puesto);

CREATE TABLE empleado (
    id_empleado INTEGER NOT NULL,
    numero_empleado NVARCHAR(6) NOT NULL,
    nombre NVARCHAR(60) NOT NULL,
    apellidos NVARCHAR(80) NOT NULL,
    rfc NCHAR(13) NOT NULL,
    curp NCHAR(18) NOT NULL,
    nss NCHAR(11) NOT NULL,
    correo NVARCHAR(120) NOT NULL,
    fecha_ingreso DATE NOT NULL,
    salario_diario NUMERIC(10,2) NOT NULL,
    sindicalizado BOOLEAN NOT NULL,
    forma_pago NVARCHAR(13) NOT NULL,
    clabe NCHAR(18),
    estatus NVARCHAR(6) NOT NULL,
    fecha_baja DATE,
    id_jefe INTEGER,
    id_area INTEGER NOT NULL,
    id_puesto INTEGER NOT NULL,
    CONSTRAINT pk_empleado PRIMARY KEY (id_empleado)
) DISTRIBUTE ON (id_empleado);

CREATE TABLE usuario (
    id_usuario INTEGER NOT NULL,
    correo NVARCHAR(120) NOT NULL,
    nombre NVARCHAR(120) NOT NULL,
    hash_contrasena NVARCHAR(255) NOT NULL,
    rol NVARCHAR(10) NOT NULL,
    activo BOOLEAN NOT NULL,
    intentos_fallidos SMALLINT NOT NULL,
    bloqueado_hasta TIMESTAMP,
    hash_codigo NVARCHAR(255),
    codigo_vence_en TIMESTAMP,
    id_empleado INTEGER,
    CONSTRAINT pk_usuario PRIMARY KEY (id_usuario)
) DISTRIBUTE ON (id_usuario);

CREATE TABLE periodo (
    id_periodo INTEGER NOT NULL,
    anio SMALLINT NOT NULL,
    numero SMALLINT NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    fecha_pago DATE NOT NULL,
    estado NVARCHAR(10) NOT NULL,
    autorizado_en TIMESTAMP,
    motivo_rechazo NVARCHAR(300),
    id_usuario INTEGER,
    CONSTRAINT pk_periodo PRIMARY KEY (id_periodo)
) DISTRIBUTE ON (id_periodo);

CREATE TABLE incidencia (
    id_incidencia INTEGER NOT NULL,
    tipo NVARCHAR(11) NOT NULL,
    cantidad NUMERIC(5,2) NOT NULL,
    estado NVARCHAR(9) NOT NULL,
    comentario NVARCHAR(300),
    capturada_en TIMESTAMP NOT NULL,
    id_usuario_captura INTEGER NOT NULL,
    id_usuario_revisa INTEGER,
    id_empleado INTEGER NOT NULL,
    id_periodo INTEGER NOT NULL,
    CONSTRAINT pk_incidencia PRIMARY KEY (id_incidencia)
) DISTRIBUTE ON (id_incidencia);

CREATE TABLE recibo (
    id_recibo INTEGER NOT NULL,
    dias_pagados NUMERIC(7,4) NOT NULL,
    salario_diario NUMERIC(10,2) NOT NULL,
    sbc NUMERIC(10,2) NOT NULL,
    total_percepciones NUMERIC(12,2) NOT NULL,
    total_deducciones NUMERIC(12,2) NOT NULL,
    neto NUMERIC(12,2) NOT NULL,
    uuid_timbre CHAR(36),
    timbrado_en TIMESTAMP,
    id_empleado INTEGER NOT NULL,
    id_periodo INTEGER NOT NULL,
    CONSTRAINT pk_recibo PRIMARY KEY (id_recibo)
) DISTRIBUTE ON (id_recibo);

CREATE TABLE descuento (
    id_descuento INTEGER NOT NULL,
    tipo NVARCHAR(9) NOT NULL,
    monto_semanal NUMERIC(10,2) NOT NULL,
    monto_total NUMERIC(12,2),
    fecha_inicio DATE NOT NULL,
    activo BOOLEAN NOT NULL,
    id_empleado INTEGER NOT NULL,
    CONSTRAINT pk_descuento PRIMARY KEY (id_descuento)
) DISTRIBUTE ON (id_descuento);

CREATE TABLE concepto (
    clave NVARCHAR(20) NOT NULL,
    nombre NVARCHAR(60) NOT NULL,
    tipo NVARCHAR(10) NOT NULL,
    clave_sat NCHAR(3) NOT NULL,
    CONSTRAINT pk_concepto PRIMARY KEY (clave)
) DISTRIBUTE ON (clave);

CREATE TABLE desglose (
    id_recibo INTEGER NOT NULL,
    clave_concepto NVARCHAR(20) NOT NULL,
    importe NUMERIC(12,2) NOT NULL,
    importe_exento NUMERIC(12,2) NOT NULL,
    detalle NVARCHAR(16000) NOT NULL,
    id_descuento INTEGER,
    CONSTRAINT pk_desglose PRIMARY KEY (id_recibo, clave_concepto)
) DISTRIBUTE ON (id_recibo, clave_concepto);

CREATE TABLE bitacora (
    id_bitacora BIGINT NOT NULL,
    tabla NVARCHAR(40) NOT NULL,
    id_registro NVARCHAR(40) NOT NULL,
    accion NVARCHAR(6) NOT NULL,
    antes NVARCHAR(16000),
    despues NVARCHAR(16000),
    id_usuario_app INTEGER,
    usuario_bd NVARCHAR(63) NOT NULL,
    fecha TIMESTAMP NOT NULL,
    CONSTRAINT pk_bitacora PRIMARY KEY (id_bitacora)
) DISTRIBUTE ON (id_bitacora);

-- Llaves foráneas (al final para no depender del orden de las tablas)
ALTER TABLE usuario ADD CONSTRAINT fk_usuario_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado);
ALTER TABLE periodo ADD CONSTRAINT fk_periodo_id_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario);
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_jefe FOREIGN KEY (id_jefe) REFERENCES empleado (id_empleado);
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_area FOREIGN KEY (id_area) REFERENCES area (id_area);
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_puesto FOREIGN KEY (id_puesto) REFERENCES puesto (id_puesto);
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_usuario_captura FOREIGN KEY (id_usuario_captura) REFERENCES usuario (id_usuario);
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_usuario_revisa FOREIGN KEY (id_usuario_revisa) REFERENCES usuario (id_usuario);
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado);
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_periodo FOREIGN KEY (id_periodo) REFERENCES periodo (id_periodo);
ALTER TABLE recibo ADD CONSTRAINT fk_recibo_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado);
ALTER TABLE recibo ADD CONSTRAINT fk_recibo_id_periodo FOREIGN KEY (id_periodo) REFERENCES periodo (id_periodo);
ALTER TABLE descuento ADD CONSTRAINT fk_descuento_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado);
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_id_descuento FOREIGN KEY (id_descuento) REFERENCES descuento (id_descuento);
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_clave_concepto FOREIGN KEY (clave_concepto) REFERENCES concepto (clave);
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_id_recibo FOREIGN KEY (id_recibo) REFERENCES recibo (id_recibo);
