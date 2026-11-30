-- ==========================================================================
-- raya_logico · script para Microsoft SQL Server 2017 o posterior
-- Generado por brModelo (edición CASE) desde el modelo lógico.
-- ==========================================================================
-- REVISAR antes de ejecutar:
--   * Microsoft SQL Server 2017 o posterior no tiene ON DELETE RESTRICT: se omite y queda la regla por omisión, que también impide borrar el padre.

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;

CREATE TABLE area (
    id_area INT IDENTITY(1,1) NOT NULL,
    nombre NVARCHAR(60) NOT NULL,
    CONSTRAINT pk_area PRIMARY KEY (id_area)
);

CREATE TABLE puesto (
    id_puesto INT IDENTITY(1,1) NOT NULL,
    nombre NVARCHAR(60) NOT NULL,
    salario_minimo DECIMAL(10,2) NOT NULL,
    salario_maximo DECIMAL(10,2) NOT NULL,
    CONSTRAINT pk_puesto PRIMARY KEY (id_puesto)
);

CREATE TABLE empleado (
    id_empleado INT IDENTITY(1,1) NOT NULL,
    numero_empleado NVARCHAR(6) NOT NULL,
    nombre NVARCHAR(60) NOT NULL,
    apellidos NVARCHAR(80) NOT NULL,
    rfc NCHAR(13) NOT NULL,
    curp NCHAR(18) NOT NULL,
    nss NCHAR(11) NOT NULL,
    correo NVARCHAR(120) NOT NULL,
    fecha_ingreso DATE NOT NULL,
    salario_diario DECIMAL(10,2) NOT NULL,
    sindicalizado BIT NOT NULL,
    forma_pago NVARCHAR(13) NOT NULL,
    clabe NCHAR(18),
    estatus NVARCHAR(6) NOT NULL,
    fecha_baja DATE,
    id_jefe INT,
    id_area INT NOT NULL,
    id_puesto INT NOT NULL,
    CONSTRAINT pk_empleado PRIMARY KEY (id_empleado)
);

CREATE TABLE usuario (
    id_usuario INT IDENTITY(1,1) NOT NULL,
    correo NVARCHAR(120) NOT NULL,
    nombre NVARCHAR(120) NOT NULL,
    hash_contrasena NVARCHAR(255) NOT NULL,
    rol NVARCHAR(10) NOT NULL,
    activo BIT NOT NULL,
    intentos_fallidos SMALLINT NOT NULL,
    bloqueado_hasta DATETIME2,
    hash_codigo NVARCHAR(255),
    codigo_vence_en DATETIME2,
    id_empleado INT,
    CONSTRAINT pk_usuario PRIMARY KEY (id_usuario)
);

CREATE TABLE periodo (
    id_periodo INT IDENTITY(1,1) NOT NULL,
    anio SMALLINT NOT NULL,
    numero SMALLINT NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    fecha_pago DATE NOT NULL,
    estado NVARCHAR(10) NOT NULL,
    autorizado_en DATETIME2,
    motivo_rechazo NVARCHAR(300),
    id_usuario INT,
    CONSTRAINT pk_periodo PRIMARY KEY (id_periodo)
);

CREATE TABLE incidencia (
    id_incidencia INT IDENTITY(1,1) NOT NULL,
    tipo NVARCHAR(11) NOT NULL,
    cantidad DECIMAL(5,2) NOT NULL,
    estado NVARCHAR(9) NOT NULL,
    comentario NVARCHAR(300),
    capturada_en DATETIME2 NOT NULL,
    id_usuario_captura INT NOT NULL,
    id_usuario_revisa INT,
    id_empleado INT NOT NULL,
    id_periodo INT NOT NULL,
    CONSTRAINT pk_incidencia PRIMARY KEY (id_incidencia)
);

CREATE TABLE recibo (
    id_recibo INT IDENTITY(1,1) NOT NULL,
    dias_pagados DECIMAL(7,4) NOT NULL,
    salario_diario DECIMAL(10,2) NOT NULL,
    sbc DECIMAL(10,2) NOT NULL,
    total_percepciones DECIMAL(12,2) NOT NULL,
    total_deducciones DECIMAL(12,2) NOT NULL,
    neto DECIMAL(12,2) NOT NULL,
    uuid_timbre UNIQUEIDENTIFIER,
    timbrado_en DATETIME2,
    id_empleado INT NOT NULL,
    id_periodo INT NOT NULL,
    CONSTRAINT pk_recibo PRIMARY KEY (id_recibo)
);

CREATE TABLE descuento (
    id_descuento INT IDENTITY(1,1) NOT NULL,
    tipo NVARCHAR(9) NOT NULL,
    monto_semanal DECIMAL(10,2) NOT NULL,
    monto_total DECIMAL(12,2),
    fecha_inicio DATE NOT NULL,
    activo BIT NOT NULL,
    id_empleado INT NOT NULL,
    CONSTRAINT pk_descuento PRIMARY KEY (id_descuento)
);

CREATE TABLE concepto (
    clave NVARCHAR(20) NOT NULL,
    nombre NVARCHAR(60) NOT NULL,
    tipo NVARCHAR(10) NOT NULL,
    clave_sat NCHAR(3) NOT NULL,
    CONSTRAINT pk_concepto PRIMARY KEY (clave)
);

CREATE TABLE desglose (
    id_recibo INT NOT NULL,
    clave_concepto NVARCHAR(20) NOT NULL,
    importe DECIMAL(12,2) NOT NULL,
    importe_exento DECIMAL(12,2) NOT NULL,
    detalle NVARCHAR(MAX) NOT NULL,
    id_descuento INT,
    CONSTRAINT pk_desglose PRIMARY KEY (id_recibo, clave_concepto)
);

CREATE TABLE bitacora (
    id_bitacora BIGINT IDENTITY(1,1) NOT NULL,
    tabla NVARCHAR(40) NOT NULL,
    id_registro NVARCHAR(40) NOT NULL,
    accion NVARCHAR(6) NOT NULL,
    antes NVARCHAR(MAX),
    despues NVARCHAR(MAX),
    id_usuario_app INT,
    usuario_bd NVARCHAR(63) NOT NULL,
    fecha DATETIME2 NOT NULL,
    CONSTRAINT pk_bitacora PRIMARY KEY (id_bitacora)
);

-- Llaves foráneas (al final para no depender del orden de las tablas)
ALTER TABLE usuario ADD CONSTRAINT fk_usuario_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado) ON DELETE SET NULL;
ALTER TABLE periodo ADD CONSTRAINT fk_periodo_id_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario) ON DELETE SET NULL;
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_jefe FOREIGN KEY (id_jefe) REFERENCES empleado (id_empleado);
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_area FOREIGN KEY (id_area) REFERENCES area (id_area);
ALTER TABLE empleado ADD CONSTRAINT fk_empleado_id_puesto FOREIGN KEY (id_puesto) REFERENCES puesto (id_puesto);
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_usuario_captura FOREIGN KEY (id_usuario_captura) REFERENCES usuario (id_usuario);
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_usuario_revisa FOREIGN KEY (id_usuario_revisa) REFERENCES usuario (id_usuario) ON DELETE SET NULL;
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado);
ALTER TABLE incidencia ADD CONSTRAINT fk_incidencia_id_periodo FOREIGN KEY (id_periodo) REFERENCES periodo (id_periodo);
ALTER TABLE recibo ADD CONSTRAINT fk_recibo_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado);
ALTER TABLE recibo ADD CONSTRAINT fk_recibo_id_periodo FOREIGN KEY (id_periodo) REFERENCES periodo (id_periodo);
ALTER TABLE descuento ADD CONSTRAINT fk_descuento_id_empleado FOREIGN KEY (id_empleado) REFERENCES empleado (id_empleado);
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_id_descuento FOREIGN KEY (id_descuento) REFERENCES descuento (id_descuento) ON DELETE SET NULL;
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_clave_concepto FOREIGN KEY (clave_concepto) REFERENCES concepto (clave);
ALTER TABLE desglose ADD CONSTRAINT fk_desglose_id_recibo FOREIGN KEY (id_recibo) REFERENCES recibo (id_recibo);
