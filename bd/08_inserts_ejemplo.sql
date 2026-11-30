-- =============================================================================
--  08_inserts_ejemplo.sql · Raya 2.0 · un INSERT por tabla sobre la demostración
--
--  Se corren en orden (cada uno usa lo que insertó el anterior). Las llaves foráneas se
--  buscan por nombre/correo/número con subconsultas, así no dependen de los id.
--  La bitácora no se inserta a mano: la llenan los triggers de 03_reglas.sql.
--  Para probar sin dejar nada: BEGIN; ... ROLLBACK;
-- =============================================================================

-- 1. area
INSERT INTO area (nombre)
VALUES ('Limpieza');

-- 2. puesto (salario_maximo >= salario_minimo)
INSERT INTO puesto (nombre, salario_minimo, salario_maximo)
VALUES ('Intendente', 315.04, 380.00);

-- 3. concepto (clave_sat de 3 dígitos del catálogo del SAT)
INSERT INTO concepto (clave, nombre, tipo, clave_sat)
VALUES ('PRIMA_DOMINICAL', 'Prima dominical', 'PERCEPCION', '020');

-- 4. empleado (TRANSFERENCIA necesita CLABE; RFC, CURP y NSS con su formato)
INSERT INTO empleado (numero_empleado, nombre, apellidos, rfc, curp, nss, correo,
                      fecha_ingreso, salario_diario, sindicalizado, forma_pago, clabe,
                      id_jefe, id_area, id_puesto)
VALUES ('E0041', 'Mariana', 'Torres Vega', 'TOVM980412AB1', 'TOVM980412MPLRGR09', '12345678901',
        'mariana.torres41@teocintle.example', '2026-11-30', 340.00, FALSE, 'TRANSFERENCIA',
        '012180001234567891',
        (SELECT id_empleado FROM empleado WHERE numero_empleado = 'E0001'),
        (SELECT id_area FROM area WHERE nombre = 'Limpieza'),
        (SELECT id_puesto FROM puesto WHERE nombre = 'Intendente'));

-- 5. usuario (rol EMPLEADO exige id_empleado; hash Argon2id de 'Empleado2026')
INSERT INTO usuario (correo, nombre, hash_contrasena, rol, id_empleado)
VALUES ('mariana.torres41@teocintle.example', 'Mariana Torres Vega',
        '$argon2id$v=19$m=65536,t=3,p=4$Bj9kD2DNb2gL7TSLLKI/uQ$Qago+DWekiZt/pnnLzueAFtBVEedwzNc/sL2arY/fTw',
        'EMPLEADO',
        (SELECT id_empleado FROM empleado WHERE numero_empleado = 'E0041'));

-- 6. periodo (empieza en lunes, dura 7 días, se paga al terminar)
INSERT INTO periodo (anio, numero, fecha_inicio, fecha_fin, fecha_pago)
VALUES (2026, 50, '2026-12-07', '2026-12-13', '2026-12-14');

-- 7. descuento (un préstamo siempre lleva monto_total)
INSERT INTO descuento (tipo, monto_semanal, monto_total, id_empleado)
VALUES ('PRESTAMO', 200.00, 1000.00,
        (SELECT id_empleado FROM empleado WHERE numero_empleado = 'E0041'));

-- 8. incidencia (solo en semana ABIERTA; la captura un supervisor)
INSERT INTO incidencia (tipo, cantidad, comentario, id_usuario_captura, id_empleado, id_periodo)
VALUES ('HORAS_EXTRA', 3, 'Cubrió cierre del sábado',
        (SELECT id_usuario FROM usuario WHERE correo = 'supervisor@teocintle.example'),
        (SELECT id_empleado FROM empleado WHERE numero_empleado = 'E0041'),
        (SELECT id_periodo FROM periodo WHERE anio = 2026 AND numero = 49));

-- 9. recibo (normalmente lo genera la app al calcular; neto = percepciones - deducciones)
INSERT INTO recibo (dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto,
                    id_empleado, id_periodo)
VALUES (7, 340.00, 356.76, 2380.00, 380.00, 2000.00,
        (SELECT id_empleado FROM empleado WHERE numero_empleado = 'E0041'),
        (SELECT id_periodo FROM periodo WHERE anio = 2026 AND numero = 49));

-- 10. desglose (renglones del recibo; deben sumar sus totales para poder autorizar)
INSERT INTO desglose (id_recibo, clave_concepto, importe, importe_exento, detalle, id_descuento)
SELECT r.id_recibo, v.clave, v.importe, v.exento, v.detalle,
       CASE WHEN v.clave = 'PRESTAMO' THEN
            (SELECT id_descuento FROM descuento WHERE id_empleado = r.id_empleado AND tipo = 'PRESTAMO' AND activo)
       END
FROM recibo r
JOIN empleado e ON e.id_empleado = r.id_empleado AND e.numero_empleado = 'E0041'
JOIN periodo p  ON p.id_periodo = r.id_periodo AND p.anio = 2026 AND p.numero = 49
CROSS JOIN (VALUES
    ('SUELDO',   2380.00, 0.00, '7 días × $340.00'),
    ('ISR',       120.00, 0.00, 'Tarifa semanal art. 96 LISR'),
    ('IMSS',       60.00, 0.00, 'Cuotas obreras sobre SBC $356.76'),
    ('PRESTAMO',  200.00, 0.00, 'Abono 1 de 5')
) AS v (clave, importe, exento, detalle);

-- Revisar lo insertado
SELECT e.numero_empleado, e.nombre, a.nombre AS area, pu.nombre AS puesto, u.correo, u.rol
FROM empleado e
JOIN area a    ON a.id_area = e.id_area
JOIN puesto pu ON pu.id_puesto = e.id_puesto
LEFT JOIN usuario u ON u.id_empleado = e.id_empleado
WHERE e.numero_empleado = 'E0041';

SELECT d.clave_concepto, c.tipo, d.importe, d.detalle
FROM desglose d
JOIN concepto c ON c.clave = d.clave_concepto
JOIN recibo r   ON r.id_recibo = d.id_recibo
JOIN empleado e ON e.id_empleado = r.id_empleado AND e.numero_empleado = 'E0041';
