-- =============================================================================
--  04_catalogos.sql · Raya 3.0 · lo que viene de fábrica (no depende de la empresa)
--
--  * Conceptos del pago con su clave del SAT (catálogos c_TipoPercepcion y
--    c_TipoDeduccion de la nómina 1.2). Las horas extra dobles y triples comparten
--    la 019: en el CFDI se distinguen con el atributo TipoHoras.
--  * Roles y permisos del sistema.
--
--      psql -U postgres -d raya3 -f raya3/bd/04_catalogos.sql
-- =============================================================================

INSERT INTO concepto (clave, nombre, tipo, clave_sat) VALUES
    ('SUELDO',              'Sueldo',                          'PERCEPCION', '001'),
    ('HORAS_EXTRA_DOBLES',  'Horas extra dobles',              'PERCEPCION', '019'),
    ('HORAS_EXTRA_TRIPLES', 'Horas extra triples',             'PERCEPCION', '019'),
    ('PREMIO_ASISTENCIA',   'Premio de asistencia',            'PERCEPCION', '049'),
    ('PREMIO_PUNTUALIDAD',  'Premio de puntualidad',           'PERCEPCION', '010'),
    ('VALES_DESPENSA',      'Vales de despensa',               'PERCEPCION', '029'),
    ('ISR',                 'ISR retenido',                    'DEDUCCION',  '002'),
    ('IMSS',                'Cuotas IMSS del trabajador',      'DEDUCCION',  '001'),
    ('INFONAVIT',           'Crédito INFONAVIT',               'DEDUCCION',  '010'),
    ('FONACOT',             'Crédito FONACOT',                 'DEDUCCION',  '011'),
    ('CUOTA_SINDICAL',      'Cuota sindical',                  'DEDUCCION',  '019'),
    ('PRESTAMO',            'Préstamo de la empresa',          'DEDUCCION',  '012');

INSERT INTO seguridad.rol (id_rol, nombre) VALUES
    (1, 'DIRECCION'), (2, 'RH'), (3, 'NOMINAS'), (4, 'SUPERVISOR');

INSERT INTO seguridad.permiso (clave, descripcion) VALUES
    ('EMPLEADOS_VER',        'Ver la lista de empleados y sus datos'),
    ('EMPLEADOS_EDITAR',     'Dar de alta, cambiar y dar de baja empleados'),
    ('PUESTOS_EDITAR',       'Dar de alta y cambiar puestos, áreas y prestaciones'),
    ('INCIDENCIAS_CAPTURAR', 'Capturar faltas, incapacidades y horas extra'),
    ('NOMINA_GENERAR',       'Calcular (y recalcular) la nómina de una semana'),
    ('NOMINA_PAGAR',         'Marcar una semana como pagada; después ya no se toca'),
    ('BITACORA_VER',         'Ver quién cambió qué');

INSERT INTO seguridad.rol_permiso (id_rol, clave_permiso) VALUES
    (1, 'EMPLEADOS_VER'), (1, 'NOMINA_PAGAR'), (1, 'BITACORA_VER'),
    (2, 'EMPLEADOS_VER'), (2, 'EMPLEADOS_EDITAR'), (2, 'PUESTOS_EDITAR'), (2, 'INCIDENCIAS_CAPTURAR'),
    (3, 'EMPLEADOS_VER'), (3, 'NOMINA_GENERAR'),
    (4, 'EMPLEADOS_VER'), (4, 'INCIDENCIAS_CAPTURAR');

-- Los id de rol se dieron a mano: la secuencia debe seguir después del último
SELECT setval(pg_get_serial_sequence('seguridad.rol', 'id_rol'), (SELECT max(id_rol) FROM seguridad.rol));
