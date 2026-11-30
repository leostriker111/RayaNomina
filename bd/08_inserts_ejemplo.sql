-- =============================================================================
--  08_inserts_ejemplo.sql · Raya 2.0 · un INSERT por tabla sobre la demostración
--
--  Van en orden: cada uno usa el id que generó el anterior. Los id escritos aquí son los
--  que salen sobre la base recién creada con crear_base.ps1 -Demo.
--  RETURNING * enseña la fila que se acaba de guardar.
--  La bitácora no se inserta a mano: la llenan los triggers.
-- =============================================================================

-- 1. area  → id_area 5
INSERT INTO area (nombre)
VALUES ('Limpieza')
RETURNING *;

-- 2. puesto  → id_puesto 9
INSERT INTO puesto (nombre, salario_minimo, salario_maximo)
VALUES ('Intendente', 315.04, 380.00)
RETURNING *;

-- 3. concepto
INSERT INTO concepto (clave, nombre, tipo, clave_sat)
VALUES ('PRIMA_DOMINICAL', 'Prima dominical', 'PERCEPCION', '020')
RETURNING *;

-- 4. empleado  → id_empleado 41 (jefe 1, área 5, puesto 9)
INSERT INTO empleado (numero_empleado, nombre, apellidos, rfc, curp, nss, correo,
                      fecha_ingreso, salario_diario, forma_pago, clabe,
                      id_jefe, id_area, id_puesto)
VALUES ('E0041', 'Mariana', 'Torres Vega', 'TOVM980412AB1', 'TOVM980412MPLRGR09', '12345678901',
        'mariana.torres41@teocintle.example', '2026-11-30', 340.00, 'TRANSFERENCIA',
        '012180001234567891', 1, 5, 9)
RETURNING *;

-- 5. usuario  → id_usuario 8 (contraseña: Empleado2026)
INSERT INTO usuario (correo, nombre, hash_contrasena, rol, id_empleado)
VALUES ('mariana.torres41@teocintle.example', 'Mariana Torres Vega',
        '$argon2id$v=19$m=65536,t=3,p=4$Bj9kD2DNb2gL7TSLLKI/uQ$Qago+DWekiZt/pnnLzueAFtBVEedwzNc/sL2arY/fTw',
        'EMPLEADO', 41)
RETURNING *;

-- 6. periodo  → id_periodo 4
INSERT INTO periodo (anio, numero, fecha_inicio, fecha_fin, fecha_pago)
VALUES (2026, 50, '2026-12-07', '2026-12-13', '2026-12-14')
RETURNING *;

-- 7. descuento  → id_descuento 4
INSERT INTO descuento (tipo, monto_semanal, monto_total, id_empleado)
VALUES ('PRESTAMO', 200.00, 1000.00, 41)
RETURNING *;

-- 8. incidencia (la captura el supervisor, usuario 4, en la semana 49 = periodo 3)
INSERT INTO incidencia (tipo, cantidad, comentario, id_usuario_captura, id_empleado, id_periodo)
VALUES ('HORAS_EXTRA', 3, 'Cubrió cierre del sábado', 4, 41, 3)
RETURNING *;

-- 9. recibo  → id_recibo 81
INSERT INTO recibo (dias_pagados, salario_diario, sbc, total_percepciones,
                    total_deducciones, neto, id_empleado, id_periodo)
VALUES (7, 340.00, 356.76, 2380.00, 380.00, 2000.00, 41, 3)
RETURNING *;

-- 10. desglose (los renglones del recibo 81; varias filas en un solo INSERT)
INSERT INTO desglose (id_recibo, clave_concepto, importe, detalle, id_descuento)
VALUES (81, 'SUELDO',   2380.00, '7 días × $340.00',             NULL),
       (81, 'ISR',       120.00, 'Tarifa semanal art. 96 LISR',   NULL),
       (81, 'IMSS',       60.00, 'Cuotas obreras sobre SBC',      NULL),
       (81, 'PRESTAMO',  200.00, 'Abono 1 de 5',                  4)
RETURNING *;
