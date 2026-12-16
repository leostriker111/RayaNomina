-- =============================================================================
--  05_datos_demo.sql · Raya 3.0 · la empresa de demostración (Teocintle Panadería)
--  4 áreas, 8 puestos, 40 empleados con domicilio, historial de puestos, prestaciones,
--  descuentos, incidencias de las semanas 49 y 50 de 2026, usuarios de prueba
--  (contraseñas en raya3/LEEME.md) y la semana 49 ya calculada y pagada.
--  Todos los datos son inventados.
--
--      psql -U postgres -d raya3 -f raya3/bd/05_datos_demo.sql
-- =============================================================================

INSERT INTO area (id_area, nombre) VALUES
    (1, 'Producción'),
    (2, 'Mostrador'),
    (3, 'Reparto'),
    (4, 'Administración');

INSERT INTO puesto (id_puesto, nombre, salario_minimo, salario_maximo, id_area) VALUES
    (1, 'Maestro panadero', 520.00, 700.00, 1),
    (2, 'Panadero', 380.00, 520.00, 1),
    (3, 'Ayudante de horno', 315.04, 400.00, 1),
    (4, 'Vendedor de mostrador', 315.04, 420.00, 2),
    (5, 'Cajero', 340.00, 450.00, 2),
    (6, 'Repartidor', 350.00, 460.00, 3),
    (7, 'Auxiliar administrativo', 420.00, 600.00, 4),
    (8, 'Gerente', 900.00, 1400.00, 4);

INSERT INTO prestacion (id_prestacion, nombre, forma_calculo, valor, requiere_asistencia, clave_concepto) VALUES
    (1, 'Vales de despensa',     'MONTO_FIJO', 150.00, FALSE, 'VALES_DESPENSA'),
    (2, 'Premio de asistencia',  'PORCENTAJE',  10.00, TRUE,  'PREMIO_ASISTENCIA'),
    (3, 'Premio de puntualidad', 'PORCENTAJE',  10.00, TRUE,  'PREMIO_PUNTUALIDAD');

-- Producción: las tres. Mostrador y reparto: vales y asistencia. Administración: vales.
INSERT INTO puesto_prestacion (id_puesto, id_prestacion) VALUES
    (1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3), (4, 1), (4, 2), (5, 1), (5, 2), (6, 1), (6, 2), (7, 1), (8, 1);

-- El jefe se pone después (UPDATE): un empleado no puede apuntar a otro que todavía no existe
INSERT INTO empleado (id_empleado, numero_empleado, nombres, primer_apellido, segundo_apellido, fecha_nacimiento,
                      rfc, curp, nss, correo, calle, numero_exterior, numero_interior, colonia, codigo_postal,
                      municipio, entidad, fecha_ingreso, salario_diario, sindicalizado, forma_pago, clabe,
                      estatus, fecha_baja, id_jefe) VALUES
    (1, 'E0001', 'José', 'Sánchez', 'Ramírez', '1976-02-04', 'SARJ760204B1C', 'SARJ760204HPLNXX01', '40018801015', 'jose.sanchez1@teocintle.example', 'Av. Reforma', '10', '1', 'Centro', '72000', 'Puebla', 'Puebla', '2015-03-02', 1200.00, FALSE, 'TRANSFERENCIA', '072650000000000019', 'ACTIVO', NULL, NULL),
    (2, 'E0002', 'Guadalupe', 'Reyes', 'Gómez', '1977-03-07', 'REGG770307C2D', 'REGG770307MPLYXX02', '50028802028', 'guadalupe.reyes2@teocintle.example', 'Calle Morelos', '47', NULL, 'La Paz', '72160', 'Puebla', 'Puebla', '2020-11-03', 480.00, FALSE, 'TRANSFERENCIA', '014650000000000022', 'ACTIVO', NULL, NULL),
    (3, 'E0003', 'Juan', 'García', 'Reyes', '1978-04-10', 'GARJ780410D3E', 'GARJ780410HPLRXX03', '60038803031', 'juan.garcia3@teocintle.example', 'Calle 5 de Mayo', '84', NULL, 'Huexotitla', '72534', 'Puebla', 'Puebla', '2021-04-04', 480.00, FALSE, 'TRANSFERENCIA', '002650000000000034', 'ACTIVO', NULL, NULL),
    (4, 'E0004', 'Rosa', 'Ramírez', 'Díaz', '1979-05-13', 'RADR790513E4F', 'RADR790513MPLMXX04', '70048804044', 'rosa.ramirez4@teocintle.example', 'Blvd. Atlixco', '121', '4', 'El Carmen', '72530', 'Puebla', 'Puebla', '2022-09-05', 620.00, TRUE, 'TRANSFERENCIA', '127650000000000045', 'ACTIVO', NULL, NULL),
    (5, 'E0005', 'Luis', 'Jiménez', 'Hernández', '1980-06-16', 'JIHL800616F5G', 'JIHL800616HPLMXX05', '80058805054', 'luis.jimenez5@teocintle.example', 'Av. Juárez', 'S/N', NULL, 'San Manuel', '72570', 'Puebla', 'Puebla', '2023-02-06', 620.00, TRUE, 'TRANSFERENCIA', '012650000000000053', 'ACTIVO', NULL, NULL),
    (6, 'E0006', 'Ana', 'Martínez', 'López', '1981-07-19', 'MALA810719G6H', 'MALA810719MPLRXN06', '30068806063', 'ana.martinez6@teocintle.example', 'Calle Allende', '195', NULL, 'Bello Horizonte', '72180', 'Puebla', 'Puebla', '2024-07-07', 620.00, TRUE, 'TRANSFERENCIA', '072650000000000064', 'ACTIVO', NULL, NULL),
    (7, 'E0007', 'Miguel', 'Cruz', 'Rodríguez', '1982-08-22', 'CURM820822H7I', 'CURM820822HPLXXX07', '40078807076', 'miguel.cruz7@teocintle.example', 'Calle 16 de Septiembre', '232', '3', 'Amor', '72140', 'Puebla', 'Puebla', '2025-12-08', 450.00, TRUE, 'EFECTIVO', NULL, 'ACTIVO', NULL, NULL),
    (8, 'E0008', 'Carmen', 'Torres', 'Cruz', '1983-09-25', 'TOCC830925I8J', 'TOCC830925MPLRRX08', '50088808089', 'carmen.torres8@teocintle.example', 'Calle Venustiano Carranza', '269', NULL, 'Volcanes', '72410', 'Puebla', 'Puebla', '2018-05-09', 450.00, TRUE, 'TRANSFERENCIA', '002650000000000089', 'ACTIVO', NULL, NULL),
    (9, 'E0009', 'Jorge', 'López', 'Morales', '1984-10-01', 'LOMJ841001J9K', 'LOMJ841001HPLPXX09', '60098809092', 'jorge.lopez9@teocintle.example', 'Calle Zaragoza', '16', NULL, 'Anzures', '72530', 'Puebla', 'Puebla', '2019-10-10', 450.00, TRUE, 'TRANSFERENCIA', '127650000000000090', 'ACTIVO', NULL, NULL),
    (10, 'E0010', 'Laura', 'Flores', 'Jiménez', '1985-11-04', 'FOJL851104K0L', 'FOJL851104MPLXXX00', '70108810006', 'laura.flores10@teocintle.example', 'Av. 31 Poniente', '53', '2', 'Santa Cruz Guadalupe', '72810', 'San Andrés Cholula', 'Puebla', '2020-03-11', 450.00, TRUE, 'TRANSFERENCIA', '012650000000000105', 'ACTIVO', NULL, NULL),
    (11, 'E0011', 'Pedro', 'Díaz', 'Gutiérrez', '1986-12-07', 'DIGP861207L1M', 'DIGP861207HPLXXX01', '80118811019', 'pedro.diaz11@teocintle.example', 'Priv. Las Flores', '90', NULL, 'Barrio de Jesús', '72770', 'San Pedro Cholula', 'Puebla', '2021-08-12', 450.00, TRUE, 'TRANSFERENCIA', '072650000000000116', 'ACTIVO', NULL, NULL),
    (12, 'E0012', 'Patricia', 'González', 'García', '1987-01-10', 'GOGP870110M2N', 'GOGP870110MPLNXX02', '30128812028', 'patricia.gonzalez12@teocintle.example', 'Calle Aquiles Serdán', '127', NULL, 'Centro', '72000', 'Puebla', 'Puebla', '2022-01-13', 450.00, TRUE, 'TRANSFERENCIA', '014650000000000129', 'ACTIVO', NULL, NULL),
    (13, 'E0013', 'Francisco', 'Gómez', 'González', '1988-02-13', 'GOGF880213N3O', 'GOGF880213HPLMXR03', '40138813031', 'francisco.gomez13@teocintle.example', 'Av. Hermanos Serdán', '164', '1', 'La Paz', '72160', 'Puebla', 'Puebla', '2023-06-14', 450.00, TRUE, 'TRANSFERENCIA', '002650000000000131', 'ACTIVO', NULL, NULL),
    (14, 'E0014', 'Leticia', 'Gutiérrez', 'Sánchez', '1989-03-16', 'GUSL890316O4P', 'GUSL890316MPLTXX04', '50148814044', 'leticia.gutierrez14@teocintle.example', 'Av. Reforma', 'S/N', NULL, 'Huexotitla', '72534', 'Puebla', 'Puebla', '2024-11-15', 450.00, TRUE, 'EFECTIVO', NULL, 'ACTIVO', NULL, NULL),
    (15, 'E0015', 'Ricardo', 'Pérez', 'Flores', '1990-04-19', 'PEFR900419P5Q', 'PEFR900419HPLRLX05', '60158815054', 'ricardo.perez15@teocintle.example', 'Calle Morelos', '238', NULL, 'El Carmen', '72530', 'Puebla', 'Puebla', '2025-04-16', 450.00, TRUE, 'TRANSFERENCIA', '012650000000000150', 'ACTIVO', NULL, NULL),
    (16, 'E0016', 'Verónica', 'Morales', 'Vázquez', '1991-05-22', 'MOVV910522Q6R', 'MOVV910522MPLRXX06', '70168816067', 'veronica.morales16@teocintle.example', 'Calle 5 de Mayo', '275', '4', 'San Manuel', '72570', 'Puebla', 'Puebla', '2018-09-17', 450.00, TRUE, 'TRANSFERENCIA', '072650000000000161', 'ACTIVO', NULL, NULL),
    (17, 'E0017', 'Alejandro', 'Ruiz', 'Torres', '1992-06-25', 'RUTA920625R7S', 'RUTA920625HPLXXL07', '80178817070', 'alejandro.ruiz17@teocintle.example', 'Blvd. Atlixco', '22', NULL, 'Bello Horizonte', '72180', 'Puebla', 'Puebla', '2019-02-18', 315.04, TRUE, 'TRANSFERENCIA', '014650000000000174', 'ACTIVO', NULL, NULL),
    (18, 'E0018', 'Silvia', 'Rodríguez', 'Ruiz', '1993-07-01', 'RORS930701S8T', 'RORS930701MPLDXX08', '30188818089', 'silvia.rodriguez18@teocintle.example', 'Av. Juárez', '59', NULL, 'Amor', '72140', 'Puebla', 'Puebla', '2020-07-19', 315.04, TRUE, 'TRANSFERENCIA', '002650000000000186', 'ACTIVO', NULL, NULL),
    (19, 'E0019', 'Fernando', 'Vázquez', 'Martínez', '1994-08-04', 'VAMF940804T9U', 'VAMF940804HPLZXX09', '40198819092', 'fernando.vazquez19@teocintle.example', 'Calle Allende', '96', '3', 'Volcanes', '72410', 'Puebla', 'Puebla', '2021-12-20', 315.04, TRUE, 'TRANSFERENCIA', '127650000000000197', 'ACTIVO', NULL, NULL),
    (20, 'E0020', 'María', 'Hernández', 'Pérez', '1995-09-07', 'HEPM950907U0V', 'HEPM950907MPLRXX00', '50208820006', 'maria.hernandez20@teocintle.example', 'Calle 16 de Septiembre', '133', NULL, 'Anzures', '72530', 'Puebla', 'Puebla', '2022-05-21', 315.04, TRUE, 'TRANSFERENCIA', '012650000000000202', 'ACTIVO', NULL, NULL),
    (21, 'E0021', 'José', 'Sánchez', 'Ramírez', '1996-10-10', 'SARJ961010V1W', 'SARJ961010HPLNXX01', '60218821019', 'jose.sanchez21@teocintle.example', 'Calle Venustiano Carranza', '170', NULL, 'Santa Cruz Guadalupe', '72810', 'San Andrés Cholula', 'Puebla', '2023-10-22', 315.04, TRUE, 'EFECTIVO', NULL, 'ACTIVO', NULL, NULL),
    (22, 'E0022', 'Guadalupe', 'Reyes', 'Gómez', '1997-11-13', 'REGG971113W2X', 'REGG971113MPLYXX02', '70228822022', 'guadalupe.reyes22@teocintle.example', 'Calle Zaragoza', '207', '2', 'Barrio de Jesús', '72770', 'San Pedro Cholula', 'Puebla', '2024-03-23', 315.04, TRUE, 'TRANSFERENCIA', '014650000000000226', 'ACTIVO', NULL, NULL),
    (23, 'E0023', 'Juan', 'García', 'Reyes', '1998-12-16', 'GARJ981216X3Y', 'GARJ981216HPLRXX03', '80238823035', 'juan.garcia23@teocintle.example', 'Av. 31 Poniente', 'S/N', NULL, 'Centro', '72000', 'Puebla', 'Puebla', '2025-08-24', 360.00, FALSE, 'TRANSFERENCIA', '002650000000000238', 'ACTIVO', NULL, NULL),
    (24, 'E0024', 'Rosa', 'Ramírez', 'Díaz', '1999-01-19', 'RADR990119Y4B', 'RADR990119MPLMXX04', '30248824044', 'rosa.ramirez24@teocintle.example', 'Priv. Las Flores', '281', NULL, 'La Paz', '72160', 'Puebla', 'Puebla', '2018-01-25', 360.00, FALSE, 'TRANSFERENCIA', '127650000000000249', 'ACTIVO', NULL, NULL),
    (25, 'E0025', 'Luis', 'Jiménez', 'Hernández', '1975-02-22', 'JIHL750222Z5C', 'JIHL750222HPLMXX05', '40258825054', 'luis.jimenez25@teocintle.example', 'Calle Aquiles Serdán', '28', '1', 'Huexotitla', '72534', 'Puebla', 'Puebla', '2019-06-26', 360.00, FALSE, 'TRANSFERENCIA', '012650000000000257', 'ACTIVO', NULL, NULL),
    (26, 'E0026', 'Ana', 'Martínez', 'López', '1976-03-25', 'MALA760325A6D', 'MALA760325MPLRXN06', '50268826067', 'ana.martinez26@teocintle.example', 'Av. Hermanos Serdán', '65', NULL, 'El Carmen', '72530', 'Puebla', 'Puebla', '2020-11-27', 360.00, FALSE, 'TRANSFERENCIA', '072650000000000268', 'ACTIVO', NULL, NULL),
    (27, 'E0027', 'Miguel', 'Cruz', 'Rodríguez', '1977-04-01', 'CURM770401B7E', 'CURM770401HPLXXX07', '60278827070', 'miguel.cruz27@teocintle.example', 'Av. Reforma', '102', NULL, 'San Manuel', '72570', 'Puebla', 'Puebla', '2021-04-28', 360.00, FALSE, 'TRANSFERENCIA', '014650000000000271', 'ACTIVO', NULL, NULL),
    (28, 'E0028', 'Carmen', 'Torres', 'Cruz', '1978-05-04', 'TOCC780504C8F', 'TOCC780504MPLRRX08', '70288828083', 'carmen.torres28@teocintle.example', 'Calle Morelos', '139', '4', 'Bello Horizonte', '72180', 'Puebla', 'Puebla', '2022-09-01', 360.00, FALSE, 'EFECTIVO', NULL, 'ACTIVO', NULL, NULL),
    (29, 'E0029', 'Jorge', 'López', 'Morales', '1979-06-07', 'LOMJ790607D9G', 'LOMJ790607HPLPXX09', '80298829096', 'jorge.lopez29@teocintle.example', 'Calle 5 de Mayo', '176', NULL, 'Amor', '72140', 'Puebla', 'Puebla', '2023-02-02', 360.00, FALSE, 'TRANSFERENCIA', '127650000000000294', 'ACTIVO', NULL, NULL),
    (30, 'E0030', 'Laura', 'Flores', 'Jiménez', '1980-07-10', 'FOJL800710E0H', 'FOJL800710MPLXXX00', '30308830006', 'laura.flores30@teocintle.example', 'Blvd. Atlixco', '213', NULL, 'Volcanes', '72410', 'Puebla', 'Puebla', '2024-07-03', 360.00, FALSE, 'TRANSFERENCIA', '012650000000000309', 'ACTIVO', NULL, NULL),
    (31, 'E0031', 'Pedro', 'Díaz', 'Gutiérrez', '1981-08-13', 'DIGP810813F1I', 'DIGP810813HPLXXX01', '40318831019', 'pedro.diaz31@teocintle.example', 'Av. Juárez', '250', '3', 'Anzures', '72530', 'Puebla', 'Puebla', '2025-12-04', 390.00, FALSE, 'TRANSFERENCIA', '072650000000000310', 'ACTIVO', NULL, NULL),
    (32, 'E0032', 'Patricia', 'González', 'García', '1982-09-16', 'GOGP820916G2J', 'GOGP820916MPLNXX02', '50328832022', 'patricia.gonzalez32@teocintle.example', 'Calle Allende', 'S/N', NULL, 'Santa Cruz Guadalupe', '72810', 'San Andrés Cholula', 'Puebla', '2018-05-05', 390.00, FALSE, 'TRANSFERENCIA', '014650000000000323', 'ACTIVO', NULL, NULL),
    (33, 'E0033', 'Francisco', 'Gómez', 'González', '1983-10-19', 'GOGF831019H3K', 'GOGF831019HPLMXR03', '60338833035', 'francisco.gomez33@teocintle.example', 'Calle 16 de Septiembre', '34', NULL, 'Barrio de Jesús', '72770', 'San Pedro Cholula', 'Puebla', '2019-10-06', 390.00, FALSE, 'TRANSFERENCIA', '002650000000000335', 'ACTIVO', NULL, NULL),
    (34, 'E0034', 'Leticia', 'Gutiérrez', 'Sánchez', '1984-11-22', 'GUSL841122I4L', 'GUSL841122MPLTXX04', '70348834048', 'leticia.gutierrez34@teocintle.example', 'Calle Venustiano Carranza', '71', '2', 'Centro', '72000', 'Puebla', 'Puebla', '2020-03-07', 390.00, FALSE, 'TRANSFERENCIA', '127650000000000346', 'ACTIVO', NULL, NULL),
    (35, 'E0035', 'Ricardo', 'Pérez', 'Flores', '1985-12-25', 'PEFR851225J5M', 'PEFR851225HPLRLX05', '80358835058', 'ricardo.perez35@teocintle.example', 'Calle Zaragoza', '108', NULL, 'La Paz', '72160', 'Puebla', 'Puebla', '2021-08-08', 400.00, TRUE, 'EFECTIVO', NULL, 'ACTIVO', NULL, NULL),
    (36, 'E0036', 'Verónica', 'Morales', 'Vázquez', '1986-01-01', 'MOVV860101K6N', 'MOVV860101MPLRXX06', '30368836067', 'veronica.morales36@teocintle.example', 'Av. 31 Poniente', '145', NULL, 'Huexotitla', '72534', 'Puebla', 'Puebla', '2022-01-09', 400.00, TRUE, 'TRANSFERENCIA', '072650000000000365', 'ACTIVO', NULL, NULL),
    (37, 'E0037', 'Alejandro', 'Ruiz', 'Torres', '1987-02-04', 'RUTA870204L7O', 'RUTA870204HPLXXL07', '40378837070', 'alejandro.ruiz37@teocintle.example', 'Priv. Las Flores', '182', '1', 'El Carmen', '72530', 'Puebla', 'Puebla', '2023-06-10', 400.00, TRUE, 'TRANSFERENCIA', '014650000000000378', 'ACTIVO', NULL, NULL),
    (38, 'E0038', 'Silvia', 'Rodríguez', 'Ruiz', '1988-03-07', 'RORS880307M8P', 'RORS880307MPLDXX08', '50388838083', 'silvia.rodriguez38@teocintle.example', 'Calle Aquiles Serdán', '219', NULL, 'San Manuel', '72570', 'Puebla', 'Puebla', '2024-11-11', 400.00, TRUE, 'TRANSFERENCIA', '002650000000000380', 'ACTIVO', NULL, NULL),
    (39, 'E0039', 'Fernando', 'Vázquez', NULL, '1989-04-10', 'VAMF890410N9Q', 'VAMF890410HPLZXX09', '60398839096', 'fernando.vazquez39@teocintle.example', 'Av. Hermanos Serdán', '256', NULL, 'Bello Horizonte', '72180', 'Puebla', 'Puebla', '2025-04-12', 400.00, TRUE, 'TRANSFERENCIA', '127650000000000391', 'ACTIVO', NULL, NULL),
    (40, 'E0040', 'María de la Luz Guadalupe', 'Hernández', 'Pérez', '1990-05-13', 'HEPM900513O0R', 'HEPM900513MPLRXX00', '70408840000', 'maria.hernandez40@teocintle.example', 'Av. Reforma', '293', '4', 'Amor', '72140', 'Puebla', 'Puebla', '2018-09-13', 400.00, TRUE, 'TRANSFERENCIA', '012650000000000406', 'ACTIVO', NULL, NULL);

UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 2;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 3;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 4;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 5;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 6;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 7;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 8;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 9;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 10;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 11;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 12;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 13;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 14;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 15;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 16;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 17;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 18;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 19;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 20;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 21;
UPDATE empleado SET id_jefe = 4 WHERE id_empleado = 22;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 23;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 24;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 25;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 26;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 27;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 28;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 29;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 30;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 31;
UPDATE empleado SET id_jefe = 31 WHERE id_empleado = 32;
UPDATE empleado SET id_jefe = 31 WHERE id_empleado = 33;
UPDATE empleado SET id_jefe = 31 WHERE id_empleado = 34;
UPDATE empleado SET id_jefe = 1 WHERE id_empleado = 35;
UPDATE empleado SET id_jefe = 35 WHERE id_empleado = 36;
UPDATE empleado SET id_jefe = 35 WHERE id_empleado = 37;
UPDATE empleado SET id_jefe = 35 WHERE id_empleado = 38;
UPDATE empleado SET id_jefe = 35 WHERE id_empleado = 39;
UPDATE empleado SET id_jefe = 35 WHERE id_empleado = 40;

-- Historial de puestos. Tres personas cambiaron de puesto: su renglón viejo tiene fecha_fin.
INSERT INTO ocupacion (id_empleado, fecha_inicio, fecha_fin, id_puesto) VALUES
    (1, '2015-03-02', NULL, 8),
    (2, '2020-11-03', '2023-05-31', 3),
    (2, '2023-06-01', NULL, 7),
    (3, '2021-04-04', NULL, 7),
    (4, '2022-09-05', NULL, 1),
    (5, '2023-02-06', NULL, 1),
    (6, '2024-07-07', NULL, 1),
    (7, '2025-12-08', NULL, 2),
    (8, '2018-05-09', NULL, 2),
    (9, '2019-10-10', '2024-03-03', 4),
    (9, '2024-03-04', NULL, 2),
    (10, '2020-03-11', NULL, 2),
    (11, '2021-08-12', NULL, 2),
    (12, '2022-01-13', NULL, 2),
    (13, '2023-06-14', NULL, 2),
    (14, '2024-11-15', NULL, 2),
    (15, '2025-04-16', NULL, 2),
    (16, '2018-09-17', NULL, 2),
    (17, '2019-02-18', NULL, 3),
    (18, '2020-07-19', NULL, 3),
    (19, '2021-12-20', NULL, 3),
    (20, '2022-05-21', NULL, 3),
    (21, '2023-10-22', NULL, 3),
    (22, '2024-03-23', NULL, 3),
    (23, '2025-08-24', NULL, 4),
    (24, '2018-01-25', NULL, 4),
    (25, '2019-06-26', NULL, 4),
    (26, '2020-11-27', NULL, 4),
    (27, '2021-04-28', NULL, 4),
    (28, '2022-09-01', NULL, 4),
    (29, '2023-02-02', NULL, 4),
    (30, '2024-07-03', NULL, 4),
    (31, '2025-12-04', NULL, 5),
    (32, '2018-05-05', NULL, 5),
    (33, '2019-10-06', NULL, 5),
    (34, '2020-03-07', NULL, 5),
    (35, '2021-08-08', NULL, 6),
    (36, '2022-01-09', NULL, 6),
    (37, '2023-06-10', NULL, 6),
    (38, '2024-11-11', NULL, 6),
    (39, '2025-04-12', NULL, 6),
    (40, '2018-09-13', NULL, 6);

INSERT INTO descuento (id_descuento, id_empleado, tipo, monto_semanal, fecha_inicio, fecha_fin) VALUES
    (1, 6, 'INFONAVIT', 185.40, '2026-11-30', NULL),
    (2, 13, 'FONACOT', 120.00, '2026-11-30', NULL),
    (3, 11, 'PRESTAMO', 150.00, '2026-11-30', NULL);

-- Incidencias: un renglón por día (entidad débil de EMPLEADO: empleado + fecha + tipo)
INSERT INTO incidencia (id_empleado, fecha, tipo, cantidad, comentario) VALUES
    (10, '2026-12-01', 'HORAS_EXTRA', 3,  'Pedido grande de conchas para posada'),
    (10, '2026-12-03', 'HORAS_EXTRA', 4,  'Pedido grande de conchas para posada'),
    (10, '2026-12-05', 'HORAS_EXTRA', 4,  NULL),
    (12, '2026-12-02', 'FALTA',       1,  'No avisó'),
    (15, '2026-12-03', 'INCAPACIDAD', 1,  'Incapacidad IMSS por enfermedad general'),
    (15, '2026-12-04', 'INCAPACIDAD', 1,  'Incapacidad IMSS por enfermedad general'),
    (18, '2026-12-04', 'HORAS_EXTRA', 2,  NULL),
    (21, '2026-12-01', 'FALTA',       1,  NULL),
    (21, '2026-12-02', 'FALTA',       1,  NULL),
    (12, '2026-12-08', 'FALTA',       1,  'Cita médica sin incapacidad'),
    (5,  '2026-12-09', 'HORAS_EXTRA', 2,  'Rosca de Reyes: prueba de receta');

-- Usuarios de prueba (contraseñas en raya3/LEEME.md). Solo el supervisor es también empleado.
INSERT INTO seguridad.usuario (id_usuario, correo, nombre, hash_contrasena, activo, id_rol, id_empleado) VALUES
    (1, 'direccion@teocintle.example',  'Elena Ruiz Gómez',   '$argon2id$v=19$m=65536,t=3,p=4$SQ4XCT2Kv9BtUSdNQGLddA$sf3darUq65NjZ8hgnCreZxP1r1M73NtHf+SrryP/sWk', TRUE, 1, NULL),
    (2, 'rh@teocintle.example',         'Gabriel Ortiz Luna', '$argon2id$v=19$m=65536,t=3,p=4$UIFAhsKcvayB+KRldIa+2w$hg6EnEQO8EQ81pvZ06nv6EX+zLYPLJzWELv1I3zXvWY', TRUE, 2, NULL),
    (3, 'nominas@teocintle.example',    'Sofía Medina Paz',   '$argon2id$v=19$m=65536,t=3,p=4$zt2H+KpT7FOQwsLhdW//sA$G8T8DylOq5noy/aOg5y39dBpLirW4c25yQXrIlIPgZA', TRUE, 3, NULL),
    (4, 'supervisor@teocintle.example', 'Rosa Ramírez Díaz',  '$argon2id$v=19$m=65536,t=3,p=4$U75duaTaSkIn8lmvET6gzA$JxDV5vyqXtArC6/BXNKYtYC0i1FR9n0kbPtnU3EKZs0', TRUE, 4, 4);

-- Los id se dieron a mano: cada secuencia debe seguir después del último
SELECT setval(pg_get_serial_sequence('area', 'id_area'),             (SELECT max(id_area) FROM area));
SELECT setval(pg_get_serial_sequence('puesto', 'id_puesto'),         (SELECT max(id_puesto) FROM puesto));
SELECT setval(pg_get_serial_sequence('prestacion', 'id_prestacion'), (SELECT max(id_prestacion) FROM prestacion));
SELECT setval(pg_get_serial_sequence('empleado', 'id_empleado'),     (SELECT max(id_empleado) FROM empleado));
SELECT setval(pg_get_serial_sequence('descuento', 'id_descuento'),   (SELECT max(id_descuento) FROM descuento));
SELECT setval(pg_get_serial_sequence('seguridad.usuario', 'id_usuario'), (SELECT max(id_usuario) FROM seguridad.usuario));

-- La semana 49 ya calculada (con el mismo código de la app) y pagada
ALTER TABLE pago DISABLE TRIGGER tg_semana_pagada;
ALTER TABLE detalle_pago DISABLE TRIGGER tg_semana_pagada;
INSERT INTO periodo (id_periodo, anio, numero, fecha_inicio, fecha_fin, fecha_pago, estado) VALUES (1, 2026, 49, '2026-11-30'::date, '2026-12-06'::date, '2026-12-06'::date, 'PAGADO');
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (1, 1, 1, 7.0000, 1200.00, 1269.04, 8550.00, 1636.92, 6913.08);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (2, 1, 2, 7.0000, 480.00, 506.96, 3510.00, 421.68, 3088.32);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (3, 1, 3, 7.0000, 480.00, 506.30, 3510.00, 421.55, 3088.45);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (4, 1, 4, 7.0000, 620.00, 653.12, 5358.00, 870.06, 4487.94);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (5, 1, 5, 7.0000, 620.00, 652.27, 5358.00, 869.90, 4488.10);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (6, 1, 6, 7.0000, 620.00, 651.42, 5358.00, 1055.13, 4302.87);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (7, 1, 7, 7.0000, 450.00, 472.19, 3930.00, 521.69, 3408.31);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (8, 1, 8, 7.0000, 450.00, 475.27, 3930.00, 522.29, 3407.71);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (9, 1, 9, 7.0000, 450.00, 475.27, 3930.00, 522.29, 3407.71);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (10, 1, 10, 7.0000, 450.00, 475.27, 5280.00, 698.83, 4581.17);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (11, 1, 11, 7.0000, 450.00, 474.66, 3930.00, 672.17, 3257.83);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (12, 1, 12, 5.8333, 450.00, 474.04, 2774.99, 314.03, 2460.96);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (13, 1, 13, 7.0000, 450.00, 473.42, 3930.00, 641.93, 3288.07);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (14, 1, 14, 7.0000, 450.00, 472.81, 3930.00, 521.81, 3408.19);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (15, 1, 15, 4.6667, 450.00, 472.19, 2670.02, 283.42, 2386.60);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (16, 1, 16, 7.0000, 450.00, 475.27, 3930.00, 522.29, 3407.71);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (17, 1, 17, 7.0000, 315.04, 332.73, 2796.34, 298.95, 2497.39);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (18, 1, 18, 7.0000, 315.04, 332.73, 2953.86, 298.95, 2654.91);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (19, 1, 19, 7.0000, 315.04, 331.87, 2796.34, 298.80, 2497.54);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (20, 1, 20, 7.0000, 315.04, 331.87, 2796.34, 298.80, 2497.54);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (21, 1, 21, 4.6667, 315.04, 331.44, 1620.20, 51.43, 1568.77);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (22, 1, 22, 7.0000, 315.04, 331.01, 2796.34, 298.66, 2497.68);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (23, 1, 23, 7.0000, 360.00, 377.75, 2922.00, 299.85, 2622.15);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (24, 1, 24, 7.0000, 360.00, 380.22, 2922.00, 300.33, 2621.67);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (25, 1, 25, 7.0000, 360.00, 380.22, 2922.00, 300.33, 2621.67);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (26, 1, 26, 7.0000, 360.00, 380.22, 2922.00, 300.33, 2621.67);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (27, 1, 27, 7.0000, 360.00, 379.73, 2922.00, 300.24, 2621.76);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (28, 1, 28, 7.0000, 360.00, 379.23, 2922.00, 300.14, 2621.86);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (29, 1, 29, 7.0000, 360.00, 378.74, 2922.00, 300.05, 2621.95);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (30, 1, 30, 7.0000, 360.00, 378.25, 2922.00, 299.95, 2622.05);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (31, 1, 31, 7.0000, 390.00, 409.23, 3153.00, 342.93, 2810.07);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (32, 1, 32, 7.0000, 390.00, 411.90, 3153.00, 343.45, 2809.55);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (33, 1, 33, 7.0000, 390.00, 411.90, 3153.00, 343.45, 2809.55);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (34, 1, 34, 7.0000, 390.00, 411.90, 3153.00, 343.45, 2809.55);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (35, 1, 35, 7.0000, 400.00, 421.92, 3230.00, 385.71, 2844.29);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (36, 1, 36, 7.0000, 400.00, 421.37, 3230.00, 385.61, 2844.39);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (37, 1, 37, 7.0000, 400.00, 420.82, 3230.00, 385.50, 2844.50);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (38, 1, 38, 7.0000, 400.00, 420.27, 3230.00, 385.39, 2844.61);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (39, 1, 39, 7.0000, 400.00, 419.73, 3230.00, 385.29, 2844.71);
INSERT INTO pago (id_pago, id_periodo, id_empleado, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto) VALUES (40, 1, 40, 7.0000, 400.00, 422.47, 3230.00, 385.82, 2844.18);
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (1, 'IMSS', 236.66, 0.00, 'SBC 1269.04 × 2.375 % + excedente 917.11 × 0.40 % × 7.0000 días = 236.66');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (1, 'ISR', 1400.26, 0.00, 'gravado 8550.00: 1304.48 + (8550.00 - 8142.76) × 23.52 % = 1400.26; menos subsidio 0 = 1400.26');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (1, 'SUELDO', 8400.00, 0.00, '1200.00 diarios × 7.0000 días = 8400.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (1, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (2, 'IMSS', 88.62, 0.00, 'SBC 506.96 × 2.375 % + excedente 155.03 × 0.40 % × 7.0000 días = 88.62');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (2, 'ISR', 333.06, 0.00, 'gravado 3510.00: 308.35 + (3510.00 - 3372.12) × 17.92 % = 333.06; menos subsidio 0 = 333.06');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (2, 'SUELDO', 3360.00, 0.00, '480.00 diarios × 7.0000 días = 3360.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (2, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (3, 'IMSS', 88.49, 0.00, 'SBC 506.30 × 2.375 % + excedente 154.37 × 0.40 % × 7.0000 días = 88.49');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (3, 'ISR', 333.06, 0.00, 'gravado 3510.00: 308.35 + (3510.00 - 3372.12) × 17.92 % = 333.06; menos subsidio 0 = 333.06');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (3, 'SUELDO', 3360.00, 0.00, '480.00 diarios × 7.0000 días = 3360.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (3, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (4, 'CUOTA_SINDICAL', 43.40, 0.00, '1 % del sueldo 4340.00 = 43.40');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (4, 'IMSS', 117.01, 0.00, 'SBC 653.12 × 2.375 % + excedente 301.19 × 0.40 % × 7.0000 días = 117.01');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (4, 'ISR', 709.65, 0.00, 'gravado 5358.00: 427.56 + (5358.00 - 4037.35) × 21.36 % = 709.65; menos subsidio 0 = 709.65');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (4, 'PREMIO_ASISTENCIA', 434.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (4340.00) = 434.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (4, 'PREMIO_PUNTUALIDAD', 434.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (4340.00) = 434.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (4, 'SUELDO', 4340.00, 0.00, '620.00 diarios × 7.0000 días = 4340.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (4, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (5, 'CUOTA_SINDICAL', 43.40, 0.00, '1 % del sueldo 4340.00 = 43.40');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (5, 'IMSS', 116.85, 0.00, 'SBC 652.27 × 2.375 % + excedente 300.34 × 0.40 % × 7.0000 días = 116.85');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (5, 'ISR', 709.65, 0.00, 'gravado 5358.00: 427.56 + (5358.00 - 4037.35) × 21.36 % = 709.65; menos subsidio 0 = 709.65');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (5, 'PREMIO_ASISTENCIA', 434.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (4340.00) = 434.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (5, 'PREMIO_PUNTUALIDAD', 434.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (4340.00) = 434.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (5, 'SUELDO', 4340.00, 0.00, '620.00 diarios × 7.0000 días = 4340.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (5, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (6, 'CUOTA_SINDICAL', 43.40, 0.00, '1 % del sueldo 4340.00 = 43.40');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (6, 'IMSS', 116.68, 0.00, 'SBC 651.42 × 2.375 % + excedente 299.49 × 0.40 % × 7.0000 días = 116.68');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (6, 'INFONAVIT', 185.40, 0.00, 'descuento fijo de 185.40 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (6, 'ISR', 709.65, 0.00, 'gravado 5358.00: 427.56 + (5358.00 - 4037.35) × 21.36 % = 709.65; menos subsidio 0 = 709.65');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (6, 'PREMIO_ASISTENCIA', 434.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (4340.00) = 434.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (6, 'PREMIO_PUNTUALIDAD', 434.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (4340.00) = 434.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (6, 'SUELDO', 4340.00, 0.00, '620.00 diarios × 7.0000 días = 4340.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (6, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (7, 'CUOTA_SINDICAL', 31.50, 0.00, '1 % del sueldo 3150.00 = 31.50');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (7, 'IMSS', 81.87, 0.00, 'SBC 472.19 × 2.375 % + excedente 120.26 × 0.40 % × 7.0000 días = 81.87');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (7, 'ISR', 408.32, 0.00, 'gravado 3930.00: 308.35 + (3930.00 - 3372.12) × 17.92 % = 408.32; menos subsidio 0 = 408.32');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (7, 'PREMIO_ASISTENCIA', 315.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (7, 'PREMIO_PUNTUALIDAD', 315.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (7, 'SUELDO', 3150.00, 0.00, '450.00 diarios × 7.0000 días = 3150.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (7, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (8, 'CUOTA_SINDICAL', 31.50, 0.00, '1 % del sueldo 3150.00 = 31.50');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (8, 'IMSS', 82.47, 0.00, 'SBC 475.27 × 2.375 % + excedente 123.34 × 0.40 % × 7.0000 días = 82.47');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (8, 'ISR', 408.32, 0.00, 'gravado 3930.00: 308.35 + (3930.00 - 3372.12) × 17.92 % = 408.32; menos subsidio 0 = 408.32');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (8, 'PREMIO_ASISTENCIA', 315.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (8, 'PREMIO_PUNTUALIDAD', 315.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (8, 'SUELDO', 3150.00, 0.00, '450.00 diarios × 7.0000 días = 3150.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (8, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (9, 'CUOTA_SINDICAL', 31.50, 0.00, '1 % del sueldo 3150.00 = 31.50');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (9, 'IMSS', 82.47, 0.00, 'SBC 475.27 × 2.375 % + excedente 123.34 × 0.40 % × 7.0000 días = 82.47');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (9, 'ISR', 408.32, 0.00, 'gravado 3930.00: 308.35 + (3930.00 - 3372.12) × 17.92 % = 408.32; menos subsidio 0 = 408.32');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (9, 'PREMIO_ASISTENCIA', 315.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (9, 'PREMIO_PUNTUALIDAD', 315.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (9, 'SUELDO', 3150.00, 0.00, '450.00 diarios × 7.0000 días = 3150.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (9, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (10, 'CUOTA_SINDICAL', 31.50, 0.00, '1 % del sueldo 3150.00 = 31.50');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (10, 'HORAS_EXTRA_DOBLES', 1012.50, 506.25, '9 h × (450.00 / 8) × 2 = 1012.50; exento 506.25');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (10, 'HORAS_EXTRA_TRIPLES', 337.50, 0.00, '2.00 h × (450.00 / 8) × 3 = 337.50; pasan de 9: gravadas');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (10, 'IMSS', 82.47, 0.00, 'SBC 475.27 × 2.375 % + excedente 123.34 × 0.40 % × 7.0000 días = 82.47');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (10, 'ISR', 584.86, 0.00, 'gravado 4773.75: 427.56 + (4773.75 - 4037.35) × 21.36 % = 584.86; menos subsidio 0 = 584.86');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (10, 'PREMIO_ASISTENCIA', 315.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (10, 'PREMIO_PUNTUALIDAD', 315.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (10, 'SUELDO', 3150.00, 0.00, '450.00 diarios × 7.0000 días = 3150.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (10, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (11, 'CUOTA_SINDICAL', 31.50, 0.00, '1 % del sueldo 3150.00 = 31.50');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (11, 'IMSS', 82.35, 0.00, 'SBC 474.66 × 2.375 % + excedente 122.73 × 0.40 % × 7.0000 días = 82.35');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (11, 'ISR', 408.32, 0.00, 'gravado 3930.00: 308.35 + (3930.00 - 3372.12) × 17.92 % = 408.32; menos subsidio 0 = 408.32');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (11, 'PREMIO_ASISTENCIA', 315.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (11, 'PREMIO_PUNTUALIDAD', 315.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (11, 'PRESTAMO', 150.00, 0.00, 'descuento fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (11, 'SUELDO', 3150.00, 0.00, '450.00 diarios × 7.0000 días = 3150.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (11, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (12, 'CUOTA_SINDICAL', 26.25, 0.00, '1 % del sueldo 2624.99 = 26.25');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (12, 'IMSS', 68.52, 0.00, 'SBC 474.04 × 2.375 % + excedente 122.11 × 0.40 % × 5.8333 días = 68.52');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (12, 'ISR', 219.26, 0.00, 'gravado 2774.99: 96.93 + (2774.99 - 1650.65) × 10.88 % = 219.26; menos subsidio 0 = 219.26');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (12, 'SUELDO', 2624.99, 0.00, '450.00 diarios × 5.8333 días = 2624.99 (1.00 faltas y 0 días de incapacidad)');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (12, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (13, 'CUOTA_SINDICAL', 31.50, 0.00, '1 % del sueldo 3150.00 = 31.50');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (13, 'FONACOT', 120.00, 0.00, 'descuento fijo de 120.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (13, 'IMSS', 82.11, 0.00, 'SBC 473.42 × 2.375 % + excedente 121.49 × 0.40 % × 7.0000 días = 82.11');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (13, 'ISR', 408.32, 0.00, 'gravado 3930.00: 308.35 + (3930.00 - 3372.12) × 17.92 % = 408.32; menos subsidio 0 = 408.32');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (13, 'PREMIO_ASISTENCIA', 315.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (13, 'PREMIO_PUNTUALIDAD', 315.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (13, 'SUELDO', 3150.00, 0.00, '450.00 diarios × 7.0000 días = 3150.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (13, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (14, 'CUOTA_SINDICAL', 31.50, 0.00, '1 % del sueldo 3150.00 = 31.50');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (14, 'IMSS', 81.99, 0.00, 'SBC 472.81 × 2.375 % + excedente 120.88 × 0.40 % × 7.0000 días = 81.99');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (14, 'ISR', 408.32, 0.00, 'gravado 3930.00: 308.35 + (3930.00 - 3372.12) × 17.92 % = 408.32; menos subsidio 0 = 408.32');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (14, 'PREMIO_ASISTENCIA', 315.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (14, 'PREMIO_PUNTUALIDAD', 315.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (14, 'SUELDO', 3150.00, 0.00, '450.00 diarios × 7.0000 días = 3150.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (14, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (15, 'CUOTA_SINDICAL', 21.00, 0.00, '1 % del sueldo 2100.02 = 21.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (15, 'IMSS', 54.58, 0.00, 'SBC 472.19 × 2.375 % + excedente 120.26 × 0.40 % × 4.6667 días = 54.58');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (15, 'ISR', 207.84, 0.00, 'gravado 2670.02: 96.93 + (2670.02 - 1650.65) × 10.88 % = 207.84; menos subsidio 0 = 207.84');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (15, 'PREMIO_ASISTENCIA', 210.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2100.02) = 210.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (15, 'PREMIO_PUNTUALIDAD', 210.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (2100.02) = 210.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (15, 'SUELDO', 2100.02, 0.00, '450.00 diarios × 4.6667 días = 2100.02 (0 faltas y 2.00 días de incapacidad)');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (15, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (16, 'CUOTA_SINDICAL', 31.50, 0.00, '1 % del sueldo 3150.00 = 31.50');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (16, 'IMSS', 82.47, 0.00, 'SBC 475.27 × 2.375 % + excedente 123.34 × 0.40 % × 7.0000 días = 82.47');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (16, 'ISR', 408.32, 0.00, 'gravado 3930.00: 308.35 + (3930.00 - 3372.12) × 17.92 % = 408.32; menos subsidio 0 = 408.32');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (16, 'PREMIO_ASISTENCIA', 315.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (16, 'PREMIO_PUNTUALIDAD', 315.00, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (3150.00) = 315.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (16, 'SUELDO', 3150.00, 0.00, '450.00 diarios × 7.0000 días = 3150.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (16, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (17, 'CUOTA_SINDICAL', 22.05, 0.00, '1 % del sueldo 2205.28 = 22.05');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (17, 'IMSS', 55.32, 0.00, 'SBC 332.73 × 2.375 % × 7.0000 días = 55.32');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (17, 'ISR', 221.58, 0.00, 'gravado 2796.34: 96.93 + (2796.34 - 1650.65) × 10.88 % = 221.58; menos subsidio 0 = 221.58');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (17, 'PREMIO_ASISTENCIA', 220.53, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2205.28) = 220.53');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (17, 'PREMIO_PUNTUALIDAD', 220.53, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (2205.28) = 220.53');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (17, 'SUELDO', 2205.28, 0.00, '315.04 diarios × 7.0000 días = 2205.28');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (17, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (18, 'CUOTA_SINDICAL', 22.05, 0.00, '1 % del sueldo 2205.28 = 22.05');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (18, 'HORAS_EXTRA_DOBLES', 157.52, 157.52, '2.00 h × (315.04 / 8) × 2 = 157.52; exento 157.52');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (18, 'IMSS', 55.32, 0.00, 'SBC 332.73 × 2.375 % × 7.0000 días = 55.32');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (18, 'ISR', 221.58, 0.00, 'gravado 2796.34: 96.93 + (2796.34 - 1650.65) × 10.88 % = 221.58; menos subsidio 0 = 221.58');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (18, 'PREMIO_ASISTENCIA', 220.53, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2205.28) = 220.53');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (18, 'PREMIO_PUNTUALIDAD', 220.53, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (2205.28) = 220.53');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (18, 'SUELDO', 2205.28, 0.00, '315.04 diarios × 7.0000 días = 2205.28');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (18, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (19, 'CUOTA_SINDICAL', 22.05, 0.00, '1 % del sueldo 2205.28 = 22.05');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (19, 'IMSS', 55.17, 0.00, 'SBC 331.87 × 2.375 % × 7.0000 días = 55.17');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (19, 'ISR', 221.58, 0.00, 'gravado 2796.34: 96.93 + (2796.34 - 1650.65) × 10.88 % = 221.58; menos subsidio 0 = 221.58');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (19, 'PREMIO_ASISTENCIA', 220.53, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2205.28) = 220.53');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (19, 'PREMIO_PUNTUALIDAD', 220.53, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (2205.28) = 220.53');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (19, 'SUELDO', 2205.28, 0.00, '315.04 diarios × 7.0000 días = 2205.28');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (19, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (20, 'CUOTA_SINDICAL', 22.05, 0.00, '1 % del sueldo 2205.28 = 22.05');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (20, 'IMSS', 55.17, 0.00, 'SBC 331.87 × 2.375 % × 7.0000 días = 55.17');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (20, 'ISR', 221.58, 0.00, 'gravado 2796.34: 96.93 + (2796.34 - 1650.65) × 10.88 % = 221.58; menos subsidio 0 = 221.58');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (20, 'PREMIO_ASISTENCIA', 220.53, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2205.28) = 220.53');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (20, 'PREMIO_PUNTUALIDAD', 220.53, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (2205.28) = 220.53');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (20, 'SUELDO', 2205.28, 0.00, '315.04 diarios × 7.0000 días = 2205.28');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (20, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (21, 'CUOTA_SINDICAL', 14.70, 0.00, '1 % del sueldo 1470.20 = 14.70');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (21, 'IMSS', 36.73, 0.00, 'SBC 331.44 × 2.375 % × 4.6667 días = 36.73');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (21, 'SUELDO', 1470.20, 0.00, '315.04 diarios × 4.6667 días = 1470.20 (2.00 faltas y 0 días de incapacidad)');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (21, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (22, 'CUOTA_SINDICAL', 22.05, 0.00, '1 % del sueldo 2205.28 = 22.05');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (22, 'IMSS', 55.03, 0.00, 'SBC 331.01 × 2.375 % × 7.0000 días = 55.03');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (22, 'ISR', 221.58, 0.00, 'gravado 2796.34: 96.93 + (2796.34 - 1650.65) × 10.88 % = 221.58; menos subsidio 0 = 221.58');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (22, 'PREMIO_ASISTENCIA', 220.53, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2205.28) = 220.53');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (22, 'PREMIO_PUNTUALIDAD', 220.53, 0.00, 'Premio de puntualidad: 10.00 % del sueldo (2205.28) = 220.53');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (22, 'SUELDO', 2205.28, 0.00, '315.04 diarios × 7.0000 días = 2205.28');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (22, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (23, 'IMSS', 63.52, 0.00, 'SBC 377.75 × 2.375 % + excedente 25.82 × 0.40 % × 7.0000 días = 63.52');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (23, 'ISR', 236.33, 0.00, 'gravado 2922.00: 232.95 + (2922.00 - 2900.86) × 16.00 % = 236.33; menos subsidio 0 = 236.33');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (23, 'PREMIO_ASISTENCIA', 252.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2520.00) = 252.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (23, 'SUELDO', 2520.00, 0.00, '360.00 diarios × 7.0000 días = 2520.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (23, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (24, 'IMSS', 64.00, 0.00, 'SBC 380.22 × 2.375 % + excedente 28.29 × 0.40 % × 7.0000 días = 64.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (24, 'ISR', 236.33, 0.00, 'gravado 2922.00: 232.95 + (2922.00 - 2900.86) × 16.00 % = 236.33; menos subsidio 0 = 236.33');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (24, 'PREMIO_ASISTENCIA', 252.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2520.00) = 252.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (24, 'SUELDO', 2520.00, 0.00, '360.00 diarios × 7.0000 días = 2520.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (24, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (25, 'IMSS', 64.00, 0.00, 'SBC 380.22 × 2.375 % + excedente 28.29 × 0.40 % × 7.0000 días = 64.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (25, 'ISR', 236.33, 0.00, 'gravado 2922.00: 232.95 + (2922.00 - 2900.86) × 16.00 % = 236.33; menos subsidio 0 = 236.33');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (25, 'PREMIO_ASISTENCIA', 252.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2520.00) = 252.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (25, 'SUELDO', 2520.00, 0.00, '360.00 diarios × 7.0000 días = 2520.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (25, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (26, 'IMSS', 64.00, 0.00, 'SBC 380.22 × 2.375 % + excedente 28.29 × 0.40 % × 7.0000 días = 64.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (26, 'ISR', 236.33, 0.00, 'gravado 2922.00: 232.95 + (2922.00 - 2900.86) × 16.00 % = 236.33; menos subsidio 0 = 236.33');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (26, 'PREMIO_ASISTENCIA', 252.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2520.00) = 252.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (26, 'SUELDO', 2520.00, 0.00, '360.00 diarios × 7.0000 días = 2520.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (26, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (27, 'IMSS', 63.91, 0.00, 'SBC 379.73 × 2.375 % + excedente 27.80 × 0.40 % × 7.0000 días = 63.91');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (27, 'ISR', 236.33, 0.00, 'gravado 2922.00: 232.95 + (2922.00 - 2900.86) × 16.00 % = 236.33; menos subsidio 0 = 236.33');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (27, 'PREMIO_ASISTENCIA', 252.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2520.00) = 252.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (27, 'SUELDO', 2520.00, 0.00, '360.00 diarios × 7.0000 días = 2520.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (27, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (28, 'IMSS', 63.81, 0.00, 'SBC 379.23 × 2.375 % + excedente 27.30 × 0.40 % × 7.0000 días = 63.81');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (28, 'ISR', 236.33, 0.00, 'gravado 2922.00: 232.95 + (2922.00 - 2900.86) × 16.00 % = 236.33; menos subsidio 0 = 236.33');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (28, 'PREMIO_ASISTENCIA', 252.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2520.00) = 252.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (28, 'SUELDO', 2520.00, 0.00, '360.00 diarios × 7.0000 días = 2520.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (28, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (29, 'IMSS', 63.72, 0.00, 'SBC 378.74 × 2.375 % + excedente 26.81 × 0.40 % × 7.0000 días = 63.72');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (29, 'ISR', 236.33, 0.00, 'gravado 2922.00: 232.95 + (2922.00 - 2900.86) × 16.00 % = 236.33; menos subsidio 0 = 236.33');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (29, 'PREMIO_ASISTENCIA', 252.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2520.00) = 252.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (29, 'SUELDO', 2520.00, 0.00, '360.00 diarios × 7.0000 días = 2520.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (29, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (30, 'IMSS', 63.62, 0.00, 'SBC 378.25 × 2.375 % + excedente 26.32 × 0.40 % × 7.0000 días = 63.62');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (30, 'ISR', 236.33, 0.00, 'gravado 2922.00: 232.95 + (2922.00 - 2900.86) × 16.00 % = 236.33; menos subsidio 0 = 236.33');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (30, 'PREMIO_ASISTENCIA', 252.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2520.00) = 252.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (30, 'SUELDO', 2520.00, 0.00, '360.00 diarios × 7.0000 días = 2520.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (30, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (31, 'IMSS', 69.64, 0.00, 'SBC 409.23 × 2.375 % + excedente 57.30 × 0.40 % × 7.0000 días = 69.64');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (31, 'ISR', 273.29, 0.00, 'gravado 3153.00: 232.95 + (3153.00 - 2900.86) × 16.00 % = 273.29; menos subsidio 0 = 273.29');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (31, 'PREMIO_ASISTENCIA', 273.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2730.00) = 273.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (31, 'SUELDO', 2730.00, 0.00, '390.00 diarios × 7.0000 días = 2730.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (31, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (32, 'IMSS', 70.16, 0.00, 'SBC 411.90 × 2.375 % + excedente 59.97 × 0.40 % × 7.0000 días = 70.16');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (32, 'ISR', 273.29, 0.00, 'gravado 3153.00: 232.95 + (3153.00 - 2900.86) × 16.00 % = 273.29; menos subsidio 0 = 273.29');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (32, 'PREMIO_ASISTENCIA', 273.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2730.00) = 273.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (32, 'SUELDO', 2730.00, 0.00, '390.00 diarios × 7.0000 días = 2730.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (32, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (33, 'IMSS', 70.16, 0.00, 'SBC 411.90 × 2.375 % + excedente 59.97 × 0.40 % × 7.0000 días = 70.16');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (33, 'ISR', 273.29, 0.00, 'gravado 3153.00: 232.95 + (3153.00 - 2900.86) × 16.00 % = 273.29; menos subsidio 0 = 273.29');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (33, 'PREMIO_ASISTENCIA', 273.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2730.00) = 273.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (33, 'SUELDO', 2730.00, 0.00, '390.00 diarios × 7.0000 días = 2730.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (33, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (34, 'IMSS', 70.16, 0.00, 'SBC 411.90 × 2.375 % + excedente 59.97 × 0.40 % × 7.0000 días = 70.16');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (34, 'ISR', 273.29, 0.00, 'gravado 3153.00: 232.95 + (3153.00 - 2900.86) × 16.00 % = 273.29; menos subsidio 0 = 273.29');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (34, 'PREMIO_ASISTENCIA', 273.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2730.00) = 273.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (34, 'SUELDO', 2730.00, 0.00, '390.00 diarios × 7.0000 días = 2730.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (34, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (35, 'CUOTA_SINDICAL', 28.00, 0.00, '1 % del sueldo 2800.00 = 28.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (35, 'IMSS', 72.10, 0.00, 'SBC 421.92 × 2.375 % + excedente 69.99 × 0.40 % × 7.0000 días = 72.10');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (35, 'ISR', 285.61, 0.00, 'gravado 3230.00: 232.95 + (3230.00 - 2900.86) × 16.00 % = 285.61; menos subsidio 0 = 285.61');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (35, 'PREMIO_ASISTENCIA', 280.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2800.00) = 280.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (35, 'SUELDO', 2800.00, 0.00, '400.00 diarios × 7.0000 días = 2800.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (35, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (36, 'CUOTA_SINDICAL', 28.00, 0.00, '1 % del sueldo 2800.00 = 28.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (36, 'IMSS', 72.00, 0.00, 'SBC 421.37 × 2.375 % + excedente 69.44 × 0.40 % × 7.0000 días = 72.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (36, 'ISR', 285.61, 0.00, 'gravado 3230.00: 232.95 + (3230.00 - 2900.86) × 16.00 % = 285.61; menos subsidio 0 = 285.61');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (36, 'PREMIO_ASISTENCIA', 280.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2800.00) = 280.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (36, 'SUELDO', 2800.00, 0.00, '400.00 diarios × 7.0000 días = 2800.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (36, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (37, 'CUOTA_SINDICAL', 28.00, 0.00, '1 % del sueldo 2800.00 = 28.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (37, 'IMSS', 71.89, 0.00, 'SBC 420.82 × 2.375 % + excedente 68.89 × 0.40 % × 7.0000 días = 71.89');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (37, 'ISR', 285.61, 0.00, 'gravado 3230.00: 232.95 + (3230.00 - 2900.86) × 16.00 % = 285.61; menos subsidio 0 = 285.61');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (37, 'PREMIO_ASISTENCIA', 280.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2800.00) = 280.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (37, 'SUELDO', 2800.00, 0.00, '400.00 diarios × 7.0000 días = 2800.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (37, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (38, 'CUOTA_SINDICAL', 28.00, 0.00, '1 % del sueldo 2800.00 = 28.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (38, 'IMSS', 71.78, 0.00, 'SBC 420.27 × 2.375 % + excedente 68.34 × 0.40 % × 7.0000 días = 71.78');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (38, 'ISR', 285.61, 0.00, 'gravado 3230.00: 232.95 + (3230.00 - 2900.86) × 16.00 % = 285.61; menos subsidio 0 = 285.61');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (38, 'PREMIO_ASISTENCIA', 280.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2800.00) = 280.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (38, 'SUELDO', 2800.00, 0.00, '400.00 diarios × 7.0000 días = 2800.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (38, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (39, 'CUOTA_SINDICAL', 28.00, 0.00, '1 % del sueldo 2800.00 = 28.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (39, 'IMSS', 71.68, 0.00, 'SBC 419.73 × 2.375 % + excedente 67.80 × 0.40 % × 7.0000 días = 71.68');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (39, 'ISR', 285.61, 0.00, 'gravado 3230.00: 232.95 + (3230.00 - 2900.86) × 16.00 % = 285.61; menos subsidio 0 = 285.61');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (39, 'PREMIO_ASISTENCIA', 280.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2800.00) = 280.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (39, 'SUELDO', 2800.00, 0.00, '400.00 diarios × 7.0000 días = 2800.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (39, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (40, 'CUOTA_SINDICAL', 28.00, 0.00, '1 % del sueldo 2800.00 = 28.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (40, 'IMSS', 72.21, 0.00, 'SBC 422.47 × 2.375 % + excedente 70.54 × 0.40 % × 7.0000 días = 72.21');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (40, 'ISR', 285.61, 0.00, 'gravado 3230.00: 232.95 + (3230.00 - 2900.86) × 16.00 % = 285.61; menos subsidio 0 = 285.61');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (40, 'PREMIO_ASISTENCIA', 280.00, 0.00, 'Premio de asistencia: 10.00 % del sueldo (2800.00) = 280.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (40, 'SUELDO', 2800.00, 0.00, '400.00 diarios × 7.0000 días = 2800.00');
INSERT INTO detalle_pago (id_pago, clave_concepto, importe, importe_exento, explicacion) VALUES (40, 'VALES_DESPENSA', 150.00, 0.00, 'Vales de despensa: monto fijo de 150.00 a la semana');
ALTER TABLE pago ENABLE TRIGGER tg_semana_pagada;
ALTER TABLE detalle_pago ENABLE TRIGGER tg_semana_pagada;
SELECT setval(pg_get_serial_sequence('periodo', 'id_periodo'), (SELECT max(id_periodo) FROM periodo));
SELECT setval(pg_get_serial_sequence('pago', 'id_pago'), (SELECT max(id_pago) FROM pago));

-- La carga de la demostración no cuenta como movimiento: la bitácora empieza vacía
TRUNCATE seguridad.bitacora;
