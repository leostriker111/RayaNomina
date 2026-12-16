-- =============================================================================
--  07_ajustar_secuencias.sql · Raya 3.0 · después de volver a correr cambios_app.sql
--
--  Por qué existe: cambios_app.sql guarda cada INSERT con su id ya escrito
--  (ej. INSERT INTO empleado (id_empleado, ...) VALUES (41, ...)). Así, al volver a
--  correrlo, cada registro queda con el MISMO id que tenía y las llaves foráneas
--  siguen apuntando a donde deben. Pero un INSERT con id escrito a mano no mueve la
--  secuencia: el siguiente alta desde la app intentaría usar el 41 otra vez y
--  chocaría. Este script pone cada secuencia después del id más alto.
--
--      psql -U postgres -d raya3 -f raya3/bd/07_ajustar_secuencias.sql
-- =============================================================================

SELECT setval(pg_get_serial_sequence('area', 'id_area'),             coalesce((SELECT max(id_area) FROM area), 0) + 1, false);
SELECT setval(pg_get_serial_sequence('puesto', 'id_puesto'),         coalesce((SELECT max(id_puesto) FROM puesto), 0) + 1, false);
SELECT setval(pg_get_serial_sequence('prestacion', 'id_prestacion'), coalesce((SELECT max(id_prestacion) FROM prestacion), 0) + 1, false);
SELECT setval(pg_get_serial_sequence('empleado', 'id_empleado'),     coalesce((SELECT max(id_empleado) FROM empleado), 0) + 1, false);
SELECT setval(pg_get_serial_sequence('descuento', 'id_descuento'),   coalesce((SELECT max(id_descuento) FROM descuento), 0) + 1, false);
SELECT setval(pg_get_serial_sequence('periodo', 'id_periodo'),       coalesce((SELECT max(id_periodo) FROM periodo), 0) + 1, false);
SELECT setval(pg_get_serial_sequence('pago', 'id_pago'),             coalesce((SELECT max(id_pago) FROM pago), 0) + 1, false);
