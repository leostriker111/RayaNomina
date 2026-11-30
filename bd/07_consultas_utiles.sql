-- =============================================================================
--  07_consultas_utiles.sql · Raya 2.0
--  Preguntas frecuentes a la base. Son las mismas de la pantalla «Consultas» de la app
--  (app/raya/consultas.py, CONSULTAS_UTILES). Solo leen: no cambian nada.
--      psql -U postgres -d raya -f bd/07_consultas_utiles.sql
-- =============================================================================

-- 1. Plantilla activa por área
--    Cuánta gente hay en cada área y cuánto suman sus salarios diarios. Para planear turnos o presupuesto.
SELECT a.nombre AS area, count(*) AS empleados, sum(e.salario_diario) AS suma_salarios_diarios
FROM empleado e JOIN area a ON a.id_area = e.id_area
WHERE e.estatus = 'ACTIVO'
GROUP BY a.nombre ORDER BY empleados DESC;

-- 2. Salarios fuera del tabulador
--    Empleados cuyo salario no cae en el rango de su puesto. Para revisarlos antes de un aumento.
SELECT e.numero_empleado, e.nombre || ' ' || e.apellidos AS empleado, p.nombre AS puesto,
       e.salario_diario, p.salario_minimo, p.salario_maximo
FROM empleado e JOIN puesto p ON p.id_puesto = e.id_puesto
WHERE e.estatus = 'ACTIVO'
  AND (e.salario_diario < p.salario_minimo OR e.salario_diario > p.salario_maximo);

-- 3. Quién reporta a quién
--    El organigrama: cada empleado con su jefe directo (relación recursiva). Para saber a quién avisar.
SELECT j.nombre || ' ' || j.apellidos AS jefe, e.nombre || ' ' || e.apellidos AS empleado
FROM empleado e LEFT JOIN empleado j ON j.id_empleado = e.id_jefe
WHERE e.estatus = 'ACTIVO'
ORDER BY jefe NULLS FIRST, empleado;

-- 4. Costo de cada semana
--    Percepciones, deducciones y neto de cada semana. Para comparar semanas o preparar el flujo de caja.
SELECT p.anio, p.numero, p.estado, count(r.id_recibo) AS recibos,
       sum(r.total_percepciones) AS percepciones, sum(r.total_deducciones) AS deducciones, sum(r.neto) AS neto
FROM periodo p LEFT JOIN recibo r ON r.id_periodo = p.id_periodo
GROUP BY p.id_periodo ORDER BY p.fecha_inicio DESC;

-- 5. Horas extra del año por empleado
--    Quién trabaja más tiempo extra. Para detectar falta de personal o abusos del límite legal.
SELECT e.nombre || ' ' || e.apellidos AS empleado, sum(i.cantidad) AS horas_extra, count(*) AS semanas
FROM incidencia i JOIN empleado e ON e.id_empleado = i.id_empleado
WHERE i.tipo = 'HORAS_EXTRA' AND i.estado = 'APROBADA'
GROUP BY e.id_empleado ORDER BY horas_extra DESC;

-- 6. Faltas e incapacidades del año
--    Ausencias aprobadas por empleado. Para el expediente o para hablar con quien falta seguido.
SELECT e.nombre || ' ' || e.apellidos AS empleado,
       coalesce(sum(i.cantidad) FILTER (WHERE i.tipo = 'FALTA'), 0) AS faltas,
       coalesce(sum(i.cantidad) FILTER (WHERE i.tipo = 'INCAPACIDAD'), 0) AS dias_incapacidad
FROM incidencia i JOIN empleado e ON e.id_empleado = i.id_empleado
WHERE i.tipo IN ('FALTA', 'INCAPACIDAD') AND i.estado = 'APROBADA'
GROUP BY e.id_empleado ORDER BY faltas DESC;

-- 7. Préstamos y créditos con saldo
--    Qué debe cada quien y cuánto lleva pagado (el saldo se calcula, no se guarda). Para finanzas.
SELECT e.nombre || ' ' || e.apellidos AS empleado, s.tipo, s.monto_semanal, s.monto_total, s.cobrado, s.saldo
FROM v_saldo_descuento s JOIN empleado e ON e.id_empleado = s.id_empleado
WHERE s.activo ORDER BY s.tipo, empleado;

-- 8. ISR e IMSS retenidos por semana
--    Lo que se retuvo y se debe enterar al SAT y al IMSS. Para las declaraciones mensuales.
SELECT p.anio, p.numero,
       sum(d.importe) FILTER (WHERE d.clave_concepto = 'ISR')  AS isr,
       sum(d.importe) FILTER (WHERE d.clave_concepto = 'IMSS') AS imss
FROM desglose d JOIN recibo r ON r.id_recibo = d.id_recibo JOIN periodo p ON p.id_periodo = r.id_periodo
WHERE p.estado = 'PAGADO'
GROUP BY p.id_periodo ORDER BY p.fecha_inicio DESC;

-- 9. Cambios de salario (bitácora)
--    Cada vez que cambió un salario: antes, después, quién y cuándo. Para una auditoría o una aclaración.
SELECT b.fecha, b.id_registro AS id_empleado, b.despues ->> 'nombre' AS nombre,
       b.antes ->> 'salario_diario' AS salario_antes, b.despues ->> 'salario_diario' AS salario_despues,
       u.nombre AS quien
FROM bitacora b LEFT JOIN usuario u ON u.id_usuario = b.id_usuario_app
WHERE b.tabla = 'empleado' AND b.accion = 'CAMBIO'
  AND b.antes ->> 'salario_diario' IS DISTINCT FROM b.despues ->> 'salario_diario'
ORDER BY b.fecha DESC;

-- 10. Últimos movimientos (bitácora)
--    Las 50 operaciones más recientes en tablas sensibles. Para saber qué pasó hoy.
SELECT b.fecha, b.tabla, b.accion, b.id_registro, coalesce(u.nombre, b.usuario_bd) AS quien
FROM bitacora b LEFT JOIN usuario u ON u.id_usuario = b.id_usuario_app
ORDER BY b.fecha DESC LIMIT 50;

-- 11. Usuarios bloqueados o con intentos fallidos
--    Cuentas que alguien intentó abrir con contraseña equivocada. Para seguridad.
SELECT correo, nombre, rol, intentos_fallidos, bloqueado_hasta
FROM usuario WHERE intentos_fallidos > 0 OR bloqueado_hasta > now()
ORDER BY intentos_fallidos DESC;

-- 12. Empleados sin acceso al sistema
--    Trabajadores activos que todavía no pueden ver sus recibos. Para darles usuario.
SELECT e.numero_empleado, e.nombre || ' ' || e.apellidos AS empleado, e.correo
FROM empleado e LEFT JOIN usuario u ON u.id_empleado = e.id_empleado
WHERE e.estatus = 'ACTIVO' AND u.id_usuario IS NULL ORDER BY e.numero_empleado;
