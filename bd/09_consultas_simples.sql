-- =============================================================================
--  09_consultas_simples.sql · Raya 2.0
--  Las consultas útiles del 07 escritas solo con SELECT, FROM, JOIN, WHERE, GROUP BY,
--  ORDER BY y LIMIT. Solo leen: no cambian nada.
-- =============================================================================

-- 1. Plantilla activa por área
SELECT area.nombre AS area, COUNT(*) AS empleados, SUM(empleado.salario_diario) AS suma_salarios
FROM empleado
JOIN area ON area.id_area = empleado.id_area
WHERE empleado.estatus = 'ACTIVO'
GROUP BY area.nombre
ORDER BY empleados DESC;

-- 2. Salarios fuera del tabulador
SELECT empleado.numero_empleado, empleado.nombre, puesto.nombre AS puesto,
       empleado.salario_diario, puesto.salario_minimo, puesto.salario_maximo
FROM empleado
JOIN puesto ON puesto.id_puesto = empleado.id_puesto
WHERE empleado.salario_diario < puesto.salario_minimo
   OR empleado.salario_diario > puesto.salario_maximo;

-- 3. Cuántas personas tiene a cargo cada jefe
SELECT jefe.numero_empleado, jefe.nombre, jefe.apellidos, COUNT(*) AS a_su_cargo
FROM empleado
JOIN empleado AS jefe ON jefe.id_empleado = empleado.id_jefe
GROUP BY jefe.numero_empleado, jefe.nombre, jefe.apellidos
ORDER BY a_su_cargo DESC;

-- 4. Costo de cada semana
SELECT periodo.numero AS semana, periodo.estado, COUNT(recibo.id_recibo) AS recibos,
       SUM(recibo.total_percepciones) AS percepciones, SUM(recibo.total_deducciones) AS deducciones,
       SUM(recibo.neto) AS neto
FROM periodo
LEFT JOIN recibo ON recibo.id_periodo = periodo.id_periodo
GROUP BY periodo.numero, periodo.estado
ORDER BY periodo.numero;

-- 5. Horas extra aprobadas por empleado
SELECT empleado.numero_empleado, empleado.nombre, SUM(incidencia.cantidad) AS horas_extra
FROM incidencia
JOIN empleado ON empleado.id_empleado = incidencia.id_empleado
WHERE incidencia.tipo = 'HORAS_EXTRA' AND incidencia.estado = 'APROBADA'
GROUP BY empleado.numero_empleado, empleado.nombre
ORDER BY horas_extra DESC;

-- 6. Faltas e incapacidades aprobadas
SELECT empleado.numero_empleado, empleado.nombre, incidencia.tipo, SUM(incidencia.cantidad) AS dias
FROM incidencia
JOIN empleado ON empleado.id_empleado = incidencia.id_empleado
WHERE incidencia.tipo IN ('FALTA', 'INCAPACIDAD') AND incidencia.estado = 'APROBADA'
GROUP BY empleado.numero_empleado, empleado.nombre, incidencia.tipo
ORDER BY dias DESC;

-- 7. Préstamos y créditos con saldo
SELECT empleado.numero_empleado, empleado.nombre, v_saldo_descuento.tipo,
       v_saldo_descuento.monto_total, v_saldo_descuento.cobrado, v_saldo_descuento.saldo
FROM v_saldo_descuento
JOIN empleado ON empleado.id_empleado = v_saldo_descuento.id_empleado
WHERE v_saldo_descuento.activo = TRUE
ORDER BY v_saldo_descuento.tipo;

-- 8. ISR e IMSS retenidos por semana
SELECT periodo.numero AS semana, desglose.clave_concepto AS concepto, SUM(desglose.importe) AS total
FROM desglose
JOIN recibo ON recibo.id_recibo = desglose.id_recibo
JOIN periodo ON periodo.id_periodo = recibo.id_periodo
WHERE desglose.clave_concepto IN ('ISR', 'IMSS') AND periodo.estado = 'PAGADO'
GROUP BY periodo.numero, desglose.clave_concepto
ORDER BY periodo.numero, concepto;

-- 9. Movimientos de la bitácora por tabla
SELECT bitacora.tabla, COUNT(*) AS movimientos
FROM bitacora
GROUP BY bitacora.tabla
ORDER BY movimientos DESC;

-- 10. Últimos 5 movimientos
SELECT bitacora.fecha, bitacora.tabla, bitacora.accion, bitacora.id_registro, bitacora.usuario_bd
FROM bitacora
ORDER BY bitacora.fecha DESC
LIMIT 5;

-- 11. Usuarios por rol
SELECT usuario.rol, COUNT(*) AS usuarios
FROM usuario
GROUP BY usuario.rol
ORDER BY usuarios DESC;

-- 12. Empleados sin acceso al sistema
SELECT empleado.numero_empleado, empleado.nombre, empleado.apellidos, empleado.correo
FROM empleado
LEFT JOIN usuario ON usuario.id_empleado = empleado.id_empleado
WHERE usuario.id_usuario IS NULL
ORDER BY empleado.numero_empleado;
