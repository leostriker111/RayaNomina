-- =============================================================================
--  05_catalogos.sql · Raya 2.0 · conceptos del recibo (fijos)
--  Las claves del SAT son las del catálogo de la nómina 1.2 (c_TipoPercepcion y
--  c_TipoDeduccion). Las horas extra dobles y triples comparten la 019: en el CFDI se
--  distinguen con el atributo TipoHoras.
-- =============================================================================

INSERT INTO concepto (clave, nombre, tipo, clave_sat) VALUES
    ('SUELDO',              'Sueldo',                          'PERCEPCION', '001'),
    ('HORAS_EXTRA_DOBLES',  'Horas extra dobles',              'PERCEPCION', '019'),
    ('HORAS_EXTRA_TRIPLES', 'Horas extra triples',             'PERCEPCION', '019'),
    ('ISR',                 'ISR retenido',                    'DEDUCCION',  '002'),
    ('IMSS',                'Cuotas IMSS del trabajador',      'DEDUCCION',  '001'),
    ('INFONAVIT',           'Crédito INFONAVIT',               'DEDUCCION',  '010'),
    ('FONACOT',             'Crédito FONACOT',                 'DEDUCCION',  '011'),
    ('CUOTA_SINDICAL',      'Cuota sindical',                  'DEDUCCION',  '019'),
    ('PRESTAMO',            'Préstamo de la empresa',          'DEDUCCION',  '012');
