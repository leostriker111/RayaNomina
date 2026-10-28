-- =============================================================================
--  Deshace lo que dio de alta consultas_demo_altas.sql, para repetir la demo.
--  Se borra en orden inverso: primero lo que depende (incidencia, cuenta,
--  salario, contrato), luego el empleado y al final el puesto y el área. Al
--  revés, las llaves foráneas lo impedirían.
--  Se corre completo: en DataGrip, Ctrl+A y luego Ctrl+Enter.
-- =============================================================================
SET raya.id_usuario = '3';
SET TIME ZONE 'America/Mexico_City';

DELETE FROM incidencia        WHERE id_empleado IN (SELECT id_empleado FROM empleado WHERE id_empresa = 1 AND numero_empleado = 'T0042');
DELETE FROM cuenta_pago       WHERE id_empleado IN (SELECT id_empleado FROM empleado WHERE id_empresa = 1 AND numero_empleado = 'T0042');
DELETE FROM historial_salario WHERE id_empleado IN (SELECT id_empleado FROM empleado WHERE id_empresa = 1 AND numero_empleado = 'T0042');
DELETE FROM contrato          WHERE id_empleado IN (SELECT id_empleado FROM empleado WHERE id_empresa = 1 AND numero_empleado = 'T0042');
DELETE FROM empleado          WHERE id_empresa = 1 AND numero_empleado = 'T0042';
DELETE FROM puesto            WHERE id_empresa = 1 AND nombre = 'Repostero';
DELETE FROM area              WHERE id_empresa = 1 AND clave = 'SAT';
