-- ==========================================================================
-- raya_logico · script para IBM Informix 14
-- Generado por brModelo (edición CASE) desde el modelo lógico.
-- ==========================================================================
-- REVISAR antes de ejecutar:
--   * Para los nombres entre comillas dobles active DELIMIDENT=y en el cliente.
--   * IBM Informix 14 no tiene tipo UUID: se guarda como texto de 36 caracteres.
--   * IBM Informix 14 no tiene ON DELETE SET NULL: se omitió en usuario; la aplicación debe hacerlo antes de borrar.
--   * IBM Informix 14 no tiene ON DELETE SET NULL: se omitió en periodo; la aplicación debe hacerlo antes de borrar.
--   * IBM Informix 14 no tiene ON DELETE RESTRICT: se omite y queda la regla por omisión, que también impide borrar el padre.
--   * IBM Informix 14 no tiene ON DELETE SET NULL: se omitió en incidencia; la aplicación debe hacerlo antes de borrar.
--   * IBM Informix 14 no tiene ON DELETE SET NULL: se omitió en desglose; la aplicación debe hacerlo antes de borrar.

CREATE TABLE area (
    id_area SERIAL NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    PRIMARY KEY (id_area) CONSTRAINT pk_area
);

CREATE TABLE puesto (
    id_puesto SERIAL NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    salario_minimo DECIMAL(10,2) NOT NULL,
    salario_maximo DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (id_puesto) CONSTRAINT pk_puesto
);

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
    salario_diario DECIMAL(10,2) NOT NULL,
    sindicalizado BOOLEAN NOT NULL,
    forma_pago VARCHAR(13) NOT NULL,
    clabe CHAR(18),
    estatus VARCHAR(6) NOT NULL,
    fecha_baja DATE,
    id_jefe INTEGER,
    id_area INTEGER NOT NULL,
    id_puesto INTEGER NOT NULL,
    PRIMARY KEY (id_empleado) CONSTRAINT pk_empleado
);

CREATE TABLE usuario (
    id_usuario SERIAL NOT NULL,
    correo VARCHAR(120) NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    hash_contrasena VARCHAR(255) NOT NULL,
    rol VARCHAR(10) NOT NULL,
    activo BOOLEAN NOT NULL,
    intentos_fallidos SMALLINT NOT NULL,
    bloqueado_hasta DATETIME YEAR TO SECOND,
    hash_codigo VARCHAR(255),
    codigo_vence_en DATETIME YEAR TO SECOND,
    id_empleado INTEGER,
    PRIMARY KEY (id_usuario) CONSTRAINT pk_usuario
);

CREATE TABLE periodo (
    id_periodo SERIAL NOT NULL,
    anio SMALLINT NOT NULL,
    numero SMALLINT NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    fecha_pago DATE NOT NULL,
    estado VARCHAR(10) NOT NULL,
    autorizado_en DATETIME YEAR TO SECOND,
    motivo_rechazo LVARCHAR(300),
    id_usuario INTEGER,
    PRIMARY KEY (id_periodo) CONSTRAINT pk_periodo
);

CREATE TABLE incidencia (
    id_incidencia SERIAL NOT NULL,
    tipo VARCHAR(11) NOT NULL,
    cantidad DECIMAL(5,2) NOT NULL,
    estado VARCHAR(9) NOT NULL,
    comentario LVARCHAR(300),
    capturada_en DATETIME YEAR TO SECOND NOT NULL,
    id_usuario_captura INTEGER NOT NULL,
    id_usuario_revisa INTEGER,
    id_empleado INTEGER NOT NULL,
    id_periodo INTEGER NOT NULL,
    PRIMARY KEY (id_incidencia) CONSTRAINT pk_incidencia
);

CREATE TABLE recibo (
    id_recibo SERIAL NOT NULL,
    dias_pagados DECIMAL(7,4) NOT NULL,
    salario_diario DECIMAL(10,2) NOT NULL,
    sbc DECIMAL(10,2) NOT NULL,
    total_percepciones DECIMAL(12,2) NOT NULL,
    total_deducciones DECIMAL(12,2) NOT NULL,
    neto DECIMAL(12,2) NOT NULL,
    uuid_timbre CHAR(36),
    timbrado_en DATETIME YEAR TO SECOND,
    id_empleado INTEGER NOT NULL,
    id_periodo INTEGER NOT NULL,
    PRIMARY KEY (id_recibo) CONSTRAINT pk_recibo
);

CREATE TABLE descuento (
    id_descuento SERIAL NOT NULL,
    tipo VARCHAR(9) NOT NULL,
    monto_semanal DECIMAL(10,2) NOT NULL,
    monto_total DECIMAL(12,2),
    fecha_inicio DATE NOT NULL,
    activo BOOLEAN NOT NULL,
    id_empleado INTEGER NOT NULL,
    PRIMARY KEY (id_descuento) CONSTRAINT pk_descuento
);

CREATE TABLE concepto (
    clave VARCHAR(20) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    tipo VARCHAR(10) NOT NULL,
    clave_sat CHAR(3) NOT NULL,
    PRIMARY KEY (clave) CONSTRAINT pk_concepto
);

CREATE TABLE desglose (
    id_recibo INTEGER NOT NULL,
    clave_concepto VARCHAR(20) NOT NULL,
    importe DECIMAL(12,2) NOT NULL,
    importe_exento DECIMAL(12,2) NOT NULL,
    detalle LVARCHAR(32739) NOT NULL,
    id_descuento INTEGER,
    PRIMARY KEY (id_recibo, clave_concepto) CONSTRAINT pk_desglose
);

CREATE TABLE bitacora (
    id_bitacora BIGSERIAL NOT NULL,
    tabla VARCHAR(40) NOT NULL,
    id_registro VARCHAR(40) NOT NULL,
    accion VARCHAR(6) NOT NULL,
    antes LVARCHAR(32739),
    despues LVARCHAR(32739),
    id_usuario_app INTEGER,
    usuario_bd VARCHAR(63) NOT NULL,
    fecha DATETIME YEAR TO SECOND NOT NULL,
    PRIMARY KEY (id_bitacora) CONSTRAINT pk_bitacora
);

-- Llaves foráneas (al final para no depender del orden de las tablas)
ALTER TABLE usuario ADD CONSTRAINT FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) CONSTRAINT fk_usuario_id_empleado;
ALTER TABLE periodo ADD CONSTRAINT FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario) CONSTRAINT fk_periodo_id_usuario;
ALTER TABLE empleado ADD CONSTRAINT FOREIGN KEY (id_jefe) REFERENCES empleado (id_empleado) CONSTRAINT fk_empleado_id_jefe;
ALTER TABLE empleado ADD CONSTRAINT FOREIGN KEY (id_area) REFERENCES area (id_area) CONSTRAINT fk_empleado_id_area;
ALTER TABLE empleado ADD CONSTRAINT FOREIGN KEY (id_puesto) REFERENCES puesto (id_puesto) CONSTRAINT fk_empleado_id_puesto;
ALTER TABLE incidencia ADD CONSTRAINT FOREIGN KEY (id_usuario_captura) REFERENCES usuario (id_usuario) CONSTRAINT fk_incidencia_id_usuario_captura;
ALTER TABLE incidencia ADD CONSTRAINT FOREIGN KEY (id_usuario_revisa) REFERENCES usuario (id_usuario) CONSTRAINT fk_incidencia_id_usuario_revisa;
ALTER TABLE incidencia ADD CONSTRAINT FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) CONSTRAINT fk_incidencia_id_empleado;
ALTER TABLE incidencia ADD CONSTRAINT FOREIGN KEY (id_periodo) REFERENCES periodo (id_periodo) CONSTRAINT fk_incidencia_id_periodo;
ALTER TABLE recibo ADD CONSTRAINT FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) CONSTRAINT fk_recibo_id_empleado;
ALTER TABLE recibo ADD CONSTRAINT FOREIGN KEY (id_periodo) REFERENCES periodo (id_periodo) CONSTRAINT fk_recibo_id_periodo;
ALTER TABLE descuento ADD CONSTRAINT FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) CONSTRAINT fk_descuento_id_empleado;
ALTER TABLE desglose ADD CONSTRAINT FOREIGN KEY (id_descuento) REFERENCES descuento (id_descuento) CONSTRAINT fk_desglose_id_descuento;
ALTER TABLE desglose ADD CONSTRAINT FOREIGN KEY (clave_concepto) REFERENCES concepto (clave) CONSTRAINT fk_desglose_clave_concepto;
ALTER TABLE desglose ADD CONSTRAINT FOREIGN KEY (id_recibo) REFERENCES recibo (id_recibo) CONSTRAINT fk_desglose_id_recibo;
