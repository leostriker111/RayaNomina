/* Lógico_1: */

CREATE TABLE AREA (
    es_centro_costo BOOLEAN,
    id_area INTEGER PRIMARY KEY,
    clave VARCHAR(10),
    nombre VARCHAR(80),
    FK_EMPRESA_id_empresa INTEGER
);

CREATE TABLE EMPRESA (
    registro_patronal CHAR(11),
    id_empresa INTEGER PRIMARY KEY,
    tasa_isn NUMERIC(4,2),
    razon_social VARCHAR(200),
    rfc CHAR(12),
    prima_riesgo NUMERIC(7,5)
);

CREATE TABLE PERIODO (
    fecha_pago DATE,
    id_periodo INTEGER PRIMARY KEY,
    fecha_fin DATE,
    estado VARCHAR(16),
    anio SMALLINT,
    numero SMALLINT,
    periodicidad_pago CHAR(2),
    fecha_inicio DATE,
    FK_EMPRESA_id_empresa INTEGER
);

CREATE TABLE EMPLEADO (
    primer_apellido VARCHAR(60),
    fecha_ingreso DATE,
    numero_empleado VARCHAR(10),
    rfc CHAR(13),
    curp CHAR(18),
    nombre VARCHAR(60),
    nss CHAR(11),
    id_empleado INTEGER PRIMARY KEY,
    FK_AREA_id_area INTEGER,
    FK_PUESTO_id_puesto INTEGER
);

CREATE TABLE PUESTO (
    riesgo_puesto CHAR(2),
    nombre VARCHAR(80),
    salario_maximo NUMERIC(10,2),
    salario_minimo NUMERIC(10,2),
    id_puesto INTEGER PRIMARY KEY,
    FK_EMPRESA_id_empresa INTEGER
);

CREATE TABLE RECIBO (
    total_percepciones NUMERIC(12,2),
    salario_diario NUMERIC(10,2),
    neto NUMERIC(12,2),
    total_deducciones NUMERIC(12,2),
    dias_pagados NUMERIC(4,1),
    id_recibo INTEGER PRIMARY KEY,
    FK_PERIODO_id_periodo INTEGER,
    FK_EMPLEADO_id_empleado INTEGER
);

CREATE TABLE CONCEPTO (
    tipo VARCHAR(10),
    nombre VARCHAR(80),
    clave VARCHAR(20) PRIMARY KEY,
    clave_sat CHAR(3)
);

CREATE TABLE INCIDENCIA (
    cantidad NUMERIC(6,2),
    fecha DATE,
    estado VARCHAR(9),
    monto NUMERIC(10,2),
    id_incidencia INTEGER PRIMARY KEY,
    FK_EMPLEADO_id_empleado INTEGER,
    FK_TIPO_INCIDENCIA_clave VARCHAR(20)
);

CREATE TABLE TIPO_INCIDENCIA (
    unidad VARCHAR(5),
    efecto VARCHAR(14),
    nombre VARCHAR(60),
    clave VARCHAR(20) PRIMARY KEY
);

CREATE TABLE desglosa (
    fk_CONCEPTO_clave VARCHAR(20),
    fk_RECIBO_id_recibo INTEGER,
    importe_exento NUMERIC(12,2),
    importe_gravado NUMERIC(12,2),
    cantidad NUMERIC(8,2)
);
 
ALTER TABLE AREA ADD CONSTRAINT FK_AREA_2
    FOREIGN KEY (FK_EMPRESA_id_empresa)
    REFERENCES EMPRESA (id_empresa)
    ON DELETE RESTRICT;
 
ALTER TABLE PERIODO ADD CONSTRAINT FK_PERIODO_2
    FOREIGN KEY (FK_EMPRESA_id_empresa)
    REFERENCES EMPRESA (id_empresa)
    ON DELETE CASCADE;
 
ALTER TABLE EMPLEADO ADD CONSTRAINT FK_EMPLEADO_2
    FOREIGN KEY (FK_AREA_id_area)
    REFERENCES AREA (id_area)
    ON DELETE CASCADE;
 
ALTER TABLE EMPLEADO ADD CONSTRAINT FK_EMPLEADO_3
    FOREIGN KEY (FK_PUESTO_id_puesto)
    REFERENCES PUESTO (id_puesto)
    ON DELETE CASCADE;
 
ALTER TABLE PUESTO ADD CONSTRAINT FK_PUESTO_2
    FOREIGN KEY (FK_EMPRESA_id_empresa)
    REFERENCES EMPRESA (id_empresa)
    ON DELETE RESTRICT;
 
ALTER TABLE RECIBO ADD CONSTRAINT FK_RECIBO_2
    FOREIGN KEY (FK_PERIODO_id_periodo)
    REFERENCES PERIODO (id_periodo)
    ON DELETE CASCADE;
 
ALTER TABLE RECIBO ADD CONSTRAINT FK_RECIBO_3
    FOREIGN KEY (FK_EMPLEADO_id_empleado)
    REFERENCES EMPLEADO (id_empleado)
    ON DELETE CASCADE;
 
ALTER TABLE INCIDENCIA ADD CONSTRAINT FK_INCIDENCIA_2
    FOREIGN KEY (FK_EMPLEADO_id_empleado)
    REFERENCES EMPLEADO (id_empleado)
    ON DELETE CASCADE;
 
ALTER TABLE INCIDENCIA ADD CONSTRAINT FK_INCIDENCIA_3
    FOREIGN KEY (FK_TIPO_INCIDENCIA_clave)
    REFERENCES TIPO_INCIDENCIA (clave)
    ON DELETE CASCADE;
 
ALTER TABLE desglosa ADD CONSTRAINT FK_desglosa_1
    FOREIGN KEY (fk_CONCEPTO_clave)
    REFERENCES CONCEPTO (clave)
    ON DELETE RESTRICT;
 
ALTER TABLE desglosa ADD CONSTRAINT FK_desglosa_2
    FOREIGN KEY (fk_RECIBO_id_recibo)
    REFERENCES RECIBO (id_recibo)
    ON DELETE SET NULL;