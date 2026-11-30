-- ==========================================================================
-- raya_logico · script para MySQL 8
-- Generado por brModelo (edición CASE) desde el modelo lógico.
-- ==========================================================================
-- REVISAR antes de ejecutar:
--   * MySQL 8 no tiene tipo UUID: se guarda como texto de 36 caracteres.

CREATE TABLE area (
    id_area INT AUTO_INCREMENT NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    CONSTRAINT pk_area PRIMARY KEY (id_area)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE puesto (
    id_puesto INT AUTO_INCREMENT NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    salario_minimo DECIMAL(10,2) NOT NULL,
    salario_maximo DECIMAL(10,2) NOT NULL,
    CONSTRAINT pk_puesto PRIMARY KEY (id_puesto)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE empleado (
    id_empleado INT AUTO_INCREMENT NOT NULL,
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
    id_jefe INT,
    id_area INT NOT NULL,
    id_puesto INT NOT NULL,
    CONSTRAINT pk_empleado PRIMARY KEY (id_empleado)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE usuario (
    id_usuario INT AUTO_INCREMENT NOT NULL,
    correo VARCHAR(120) NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    hash_contrasena VARCHAR(255) NOT NULL,
    rol VARCHAR(10) NOT NULL,
    activo BOOLEAN NOT NULL,
    intentos_fallidos SMALLINT NOT NULL,
    bloqueado_hasta DATETIME,
    hash_codigo VARCHAR(255),
    codigo_vence_en DATETIME,
    id_empleado INT,
    CONSTRAINT pk_usuario PRIMARY KEY (id_usuario)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE periodo (
    id_periodo INT AUTO_INCREMENT NOT NULL,
    anio SMALLINT NOT NULL,
    numero SMALLINT NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    fecha_pago DATE NOT NULL,
    estado VARCHAR(10) NOT NULL,
    autorizado_en DATETIME,
    motivo_rechazo VARCHAR(300),
    id_usuario INT,
    CONSTRAINT pk_periodo PRIMARY KEY (id_periodo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE incidencia (
    id_incidencia INT AUTO_INCREMENT NOT NULL,
    tipo VARCHAR(11) NOT NULL,
    cantidad DECIMAL(5,2) NOT NULL,
    estado VARCHAR(9) NOT NULL,
    comentario VARCHAR(300),
    capturada_en DATETIME NOT NULL,
    id_usuario_captura INT NOT NULL,
    id_usuario_revisa INT,
    id_empleado INT NOT NULL,
    id_periodo INT NOT NULL,
    CONSTRAINT pk_incidencia PRIMARY KEY (id_incidencia)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE recibo (
    id_recibo INT AUTO_INCREMENT NOT NULL,
    dias_pagados DECIMAL(7,4) NOT NULL,
    salario_diario DECIMAL(10,2) NOT NULL,
    sbc DECIMAL(10,2) NOT NULL,
    total_percepciones DECIMAL(12,2) NOT NULL,
    total_deducciones DECIMAL(12,2) NOT NULL,
    neto DECIMAL(12,2) NOT NULL,
    uuid_timbre CHAR(36),
    timbrado_en DATETIME,
    id_empleado INT NOT NULL,
    id_periodo INT NOT NULL,
    CONSTRAINT pk_recibo PRIMARY KEY (id_recibo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE descuento (
    id_descuento INT AUTO_INCREMENT NOT NULL,
    tipo VARCHAR(9) NOT NULL,
    monto_semanal DECIMAL(10,2) NOT NULL,
    monto_total DECIMAL(12,2),
    fecha_inicio DATE NOT NULL,
    activo BOOLEAN NOT NULL,
    id_empleado INT NOT NULL,
    CONSTRAINT pk_descuento PRIMARY KEY (id_descuento)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE concepto (
    clave VARCHAR(20) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    tipo VARCHAR(10) NOT NULL,
    clave_sat CHAR(3) NOT NULL,
    CONSTRAINT pk_concepto PRIMARY KEY (clave)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE desglose (
    id_recibo INT NOT NULL,
    clave_concepto VARCHAR(20) NOT NULL,
    importe DECIMAL(12,2) NOT NULL,
    importe_exento DECIMAL(12,2) NOT NULL,
    detalle TEXT NOT NULL,
    id_descuento INT,
    CONSTRAINT pk_desglose PRIMARY KEY (id_recibo, clave_concepto)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE bitacora (
    id_bitacora BIGINT AUTO_INCREMENT NOT NULL,
    tabla VARCHAR(40) NOT NULL,
    id_registro VARCHAR(40) NOT NULL,
    accion VARCHAR(6) NOT NULL,
    antes JSON,
    despues JSON,
    id_usuario_app INT,
    usuario_bd VARCHAR(63) NOT NULL,
    fecha DATETIME NOT NULL,
    CONSTRAINT pk_bitacora PRIMARY KEY (id_bitacora)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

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
