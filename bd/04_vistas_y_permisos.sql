-- =============================================================================
--  04_vistas_y_permisos.sql · Raya 2.0
--
--  Una VISTA es una consulta guardada con nombre: se consulta como tabla pero no guarda
--  datos. Sirve para no repetir JOIN largos y para calcular lo que NO se guarda (por
--  ejemplo el saldo de un préstamo: se calcula sumando lo cobrado, nunca se teclea).
--
--      psql -U postgres -d raya -f bd/04_vistas_y_permisos.sql
-- =============================================================================

-- Empleado con su área, puesto y jefe, listo para mostrar
CREATE VIEW v_empleado AS
SELECT e.id_empleado, e.numero_empleado,
       e.nombre || ' ' || e.apellidos            AS nombre_completo,
       e.rfc, e.curp, e.nss, e.correo, e.fecha_ingreso, e.salario_diario, e.sindicalizado,
       e.forma_pago, e.clabe, e.estatus, e.fecha_baja,
       a.nombre                                  AS area,
       p.nombre                                  AS puesto,
       j.nombre || ' ' || j.apellidos            AS jefe
FROM empleado e
JOIN area a        ON a.id_area = e.id_area
JOIN puesto p      ON p.id_puesto = e.id_puesto
LEFT JOIN empleado j ON j.id_empleado = e.id_jefe;
COMMENT ON VIEW v_empleado IS 'Empleado con los nombres de su área, puesto y jefe';

-- Cuánto se ha cobrado de cada descuento y cuánto falta (solo cuenta semanas PAGADAS)
CREATE VIEW v_saldo_descuento AS
SELECT d.id_descuento, d.id_empleado, d.tipo, d.monto_semanal, d.monto_total, d.activo,
       coalesce(sum(g.importe) FILTER (WHERE p.estado = 'PAGADO'), 0)                AS cobrado,
       d.monto_total - coalesce(sum(g.importe) FILTER (WHERE p.estado = 'PAGADO'), 0) AS saldo
FROM descuento d
LEFT JOIN desglose g ON g.id_descuento = d.id_descuento
LEFT JOIN recibo r   ON r.id_recibo = g.id_recibo
LEFT JOIN periodo p  ON p.id_periodo = r.id_periodo
GROUP BY d.id_descuento;
COMMENT ON VIEW v_saldo_descuento IS 'Saldo de cada descuento = total - lo cobrado en semanas pagadas (NULL si no tiene total)';

-- Renglones del recibo con el nombre del concepto
CREATE VIEW v_recibo_detalle AS
SELECT r.id_periodo, r.id_empleado, g.id_recibo, c.tipo, c.clave, c.nombre, c.clave_sat,
       g.importe, g.importe_exento, g.importe - g.importe_exento AS importe_gravado, g.detalle
FROM desglose g
JOIN recibo r   ON r.id_recibo = g.id_recibo
JOIN concepto c ON c.clave = g.clave_concepto;
COMMENT ON VIEW v_recibo_detalle IS 'Cada renglón de cada recibo, con nombre y clave del SAT';

-- Costo de la nómina por semana y área (lo que Dirección revisa antes de autorizar)
CREATE VIEW v_nomina_por_area AS
SELECT r.id_periodo, a.nombre AS area, count(*) AS empleados,
       sum(r.total_percepciones) AS percepciones,
       sum(r.total_deducciones)  AS deducciones,
       sum(r.neto)               AS neto
FROM recibo r
JOIN empleado e ON e.id_empleado = r.id_empleado
JOIN area a     ON a.id_area = e.id_area
GROUP BY r.id_periodo, a.nombre;
COMMENT ON VIEW v_nomina_por_area IS 'Totales de una semana por área';

-- -----------------------------------------------------------------------------
-- Permisos del usuario de la aplicación (menor privilegio)
-- -----------------------------------------------------------------------------
GRANT CONNECT ON DATABASE raya TO raya_app;
GRANT USAGE ON SCHEMA public TO raya_app;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO raya_app;          -- leer todo (vistas incluidas)
GRANT INSERT, UPDATE ON area, puesto, empleado, usuario, periodo, incidencia, descuento, recibo, desglose
    TO raya_app;
-- Borrar solo lo que se recalcula (recibos y renglones de una semana abierta) e incidencias
-- capturadas por error; los triggers impiden hacerlo en semanas cerradas.
GRANT DELETE ON recibo, desglose, incidencia TO raya_app;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO raya_app;
-- La bitácora y el catálogo de conceptos: solo lectura para la app
REVOKE INSERT, UPDATE, DELETE ON bitacora, concepto FROM raya_app;
