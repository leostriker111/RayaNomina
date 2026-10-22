-- =============================================================================
--  07_vistas_y_permisos.sql · Vistas de consulta y permisos de la aplicación
--  Una VISTA es una consulta guardada con nombre: se consulta como si fuera
--  tabla, pero no guarda datos propios. Sirve para que los reportes no repitan
--  JOIN largos y para dar permiso a "la consulta" sin dar permiso a las tablas.
-- =============================================================================

\connect nomina

-- Empleado con su contrato vigente, salario actual, área, puesto, turno y forma de pago
CREATE VIEW v_empleado_vigente AS
SELECT e.id_empleado, e.id_empresa, e.numero_empleado,
       e.nombre || ' ' || e.primer_apellido || coalesce(' ' || e.segundo_apellido, '') AS nombre_completo,
       e.rfc, e.curp, e.nss, e.correo, e.fecha_ingreso, e.estatus,
       a.clave AS area, a.nombre AS nombre_area, p.nombre AS puesto, t.nombre AS turno,
       t.tipo_jornada, t.horas_diarias,
       c.tipo_contrato, c.modalidad, c.fecha_fin, c.fin_modalidad, c.periodicidad_pago,
       c.salario_diario,
       (SELECT h.sdi FROM historial_salario h
        WHERE h.id_empleado = e.id_empleado ORDER BY h.vigente_desde DESC LIMIT 1) AS sdi,
       cp.metodo AS metodo_pago, b.nombre_corto AS banco,
       '****' || right(cp.clabe, 4) AS clabe_enmascarada                       -- RNF-02
FROM empleado e
JOIN area a        ON a.id_area = e.id_area
JOIN puesto p      ON p.id_puesto = e.id_puesto
JOIN turno t       ON t.id_turno = e.id_turno
LEFT JOIN contrato c    ON c.id_empleado = e.id_empleado AND c.vigente
LEFT JOIN cuenta_pago cp ON cp.id_empleado = e.id_empleado AND cp.activa
LEFT JOIN banco b       ON b.clave = cp.clave_banco;
COMMENT ON VIEW v_empleado_vigente IS 'Empleado con contrato vigente, último SDI y forma de pago (CLABE enmascarada)';

-- Costo total de un periodo por área (RF-REP-01): lo que Finanzas necesita
CREATE VIEW v_costo_periodo AS
SELECT r.id_periodo, a.clave AS area, a.nombre AS nombre_area,
       count(*)                                        AS empleados,
       sum(r.total_percepciones)                       AS percepciones,
       sum(r.total_deducciones)                        AS deducciones,
       sum(r.neto)                                     AS neto,
       sum(r.costo_patronal)                           AS costo_patronal,
       sum(r.total_percepciones + r.costo_patronal)    AS costo_total
FROM recibo r
JOIN empleado e ON e.id_empleado = r.id_empleado
JOIN area a     ON a.id_area = e.id_area
GROUP BY r.id_periodo, a.clave, a.nombre;
COMMENT ON VIEW v_costo_periodo IS 'Costo de la nómina por periodo y centro de costo';

-- Renglones del recibo con nombre y clave SAT del concepto
CREATE VIEW v_recibo_detalle AS
SELECT rc.id_recibo, r.id_periodo, r.id_empleado, c.tipo, c.clave, c.nombre, c.clave_sat,
       rc.importe_gravado, rc.importe_exento, rc.importe_gravado + rc.importe_exento AS importe,
       rc.cantidad, rc.detalle
FROM recibo_concepto rc
JOIN recibo r   ON r.id_recibo = rc.id_recibo
JOIN concepto c ON c.clave = rc.clave_concepto;

-- Contratos que vencen en los próximos 15 días (RF-EMPL-07)
CREATE VIEW v_contratos_por_vencer AS
SELECT e.numero_empleado, e.nombre || ' ' || e.primer_apellido AS empleado,
       c.tipo_contrato, c.modalidad,
       least(c.fecha_fin, c.fin_modalidad) AS vence
FROM contrato c JOIN empleado e ON e.id_empleado = c.id_empleado
WHERE c.vigente AND e.estatus = 'ACTIVO'
  AND least(c.fecha_fin, c.fin_modalidad) BETWEEN current_date AND current_date + 15;

-- ----------------------------------------------------------------------------
-- Permisos del usuario de la aplicación (menor privilegio)
-- ----------------------------------------------------------------------------
GRANT CONNECT ON DATABASE nomina TO raya_app;
GRANT USAGE ON SCHEMA public TO raya_app;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO raya_app;
GRANT INSERT, UPDATE ON empresa, area, area_supervisor, puesto, turno, archivo, certificado_csd, empleado,
      contrato, historial_salario, cuenta_pago, credito, prestacion, prestacion_puesto, prestacion_empleado,
      documento, registro_jornada, incidencia, periodo, recibo, recibo_concepto, dispersion, cfdi, correo
      TO raya_app;
-- Recibos de un periodo que se recalcula sí se pueden borrar (el trigger lo impide si ya se autorizó)
GRANT DELETE ON recibo, recibo_concepto TO raya_app;
-- Reasignar las áreas de un supervisor es borrar sus renglones y volver a ponerlos
GRANT DELETE ON area_supervisor TO raya_app;
-- La bitácora solo la escribe el trigger: la app puede leerla, nunca modificarla
REVOKE INSERT, UPDATE, DELETE ON bitacora_auditoria FROM raya_app;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO raya_app;
