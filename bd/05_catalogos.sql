-- =============================================================================
--  05_catalogos.sql · Catálogos fijos: conceptos del recibo e incidencias
--  (los bancos vienen del catálogo c_Banco del SAT en 05b_bancos_sat.sql)
-- =============================================================================

\connect nomina

-- clave interna, nombre, tipo, clave del SAT, orden de prelación (solo deducciones, RN-15)
INSERT INTO concepto VALUES
    -- Percepciones (c_TipoPercepcion)
    ('SUELDO',              'Sueldo',                                'PERCEPCION', '001', NULL),
    ('VACACIONES',          'Sueldo de días de vacaciones',          'PERCEPCION', '001', NULL),
    ('HORAS_EXTRA_DOBLES',  'Horas extra dobles',                    'PERCEPCION', '019', NULL),
    ('HORAS_EXTRA_TRIPLES', 'Horas extra triples',                   'PERCEPCION', '019', NULL),
    ('PRIMA_DOMINICAL',     'Prima dominical',                       'PERCEPCION', '020', NULL),
    ('FESTIVO_TRABAJADO',   'Descanso obligatorio trabajado',        'PERCEPCION', '038', NULL),
    ('PRIMA_VACACIONAL',    'Prima vacacional',                      'PERCEPCION', '021', NULL),
    ('AGUINALDO',           'Aguinaldo',                             'PERCEPCION', '002', NULL),
    ('PTU',                 'Participación de utilidades',           'PERCEPCION', '003', NULL),
    ('PREMIO_PUNTUALIDAD',  'Premio de puntualidad',                 'PERCEPCION', '010', NULL),
    ('PREMIO_ASISTENCIA',   'Premio de asistencia',                  'PERCEPCION', '049', NULL),
    ('VALES_DESPENSA',      'Vales de despensa',                     'PERCEPCION', '029', NULL),
    ('FONDO_AHORRO_EMPRESA','Fondo de ahorro (aportación patronal)', 'PERCEPCION', '005', NULL),
    ('COMISIONES',          'Comisiones por venta',                  'PERCEPCION', '028', NULL),
    -- Al terminar la relación de trabajo (finiquito y liquidación)
    ('PRIMA_ANTIGUEDAD',    'Prima de antigüedad (art. 162 LFT)',    'PERCEPCION', '022', NULL),
    ('INDEMNIZACION',       'Indemnización (art. 50 LFT)',           'PERCEPCION', '025', NULL),
    -- Deducciones (c_TipoDeduccion), en orden de prelación
    ('ISR',                 'ISR retenido',                          'DEDUCCION',  '002', 1),
    ('IMSS',                'Cuotas IMSS del trabajador',            'DEDUCCION',  '001', 2),
    ('PENSION_ALIMENTICIA', 'Pensión alimenticia',                   'DEDUCCION',  '007', 3),
    ('INFONAVIT',           'Crédito INFONAVIT',                     'DEDUCCION',  '010', 4),
    ('FONACOT',             'Crédito FONACOT',                       'DEDUCCION',  '011', 5),
    ('CUOTA_SINDICAL',      'Cuota sindical ordinaria',              'DEDUCCION',  '019', 6),
    ('PRESTAMO_EMPRESA',    'Préstamo de la empresa',                'DEDUCCION',  '012', 7),
    ('DANO',                'Cobro por daño o avería',               'DEDUCCION',  '016', 8),
    ('FONDO_AHORRO',        'Fondo de ahorro (trabajador + empresa)','DEDUCCION',  '004', 9),
    -- Otros pagos (c_TipoOtroPago)
    ('SUBSIDIO_EMPLEO',     'Subsidio para el empleo',               'OTRO_PAGO',  '002', NULL),
    -- Costos del patrón: no salen en el recibo del trabajador
    ('IMSS_PATRONAL',       'Cuotas IMSS patronales',                'PATRONAL',   NULL, NULL),
    ('INFONAVIT_PATRONAL',  'Aportación INFONAVIT 5 %',              'PATRONAL',   NULL, NULL),
    ('ISN',                 'Impuesto sobre nómina estatal',         'PATRONAL',   NULL, NULL);

INSERT INTO tipo_incidencia VALUES
    ('FALTA',              'Falta injustificada',            'DESCUENTA_DIA',  'DIAS',  FALSE),
    ('RETARDO',            'Retardo',                        'INFORMATIVA',    'VECES', FALSE),
    ('HORAS_EXTRA',        'Horas extra',                    'PAGA_ADICIONAL', 'HORAS', FALSE),
    ('INCAPACIDAD',        'Incapacidad del IMSS',           'DESCUENTA_DIA',  'DIAS',  TRUE),
    ('PERMISO_CON_GOCE',   'Permiso con goce de sueldo',     'INFORMATIVA',    'DIAS',  FALSE),
    ('PERMISO_SIN_GOCE',   'Permiso sin goce de sueldo',     'DESCUENTA_DIA',  'DIAS',  FALSE),
    ('VACACIONES',         'Vacaciones',                     'PAGA_ADICIONAL', 'DIAS',  FALSE),
    ('DOMINGO_TRABAJADO',  'Domingo trabajado',              'PAGA_ADICIONAL', 'DIAS',  FALSE),
    ('FESTIVO_TRABAJADO',  'Descanso obligatorio trabajado', 'PAGA_ADICIONAL', 'DIAS',  FALSE),
    ('COMISION_VENTA',     'Venta con comisión',             'PAGA_ADICIONAL', 'PESOS', FALSE),
    ('DANO',               'Daño o avería reportada',        'COBRO',          'PESOS', FALSE);
