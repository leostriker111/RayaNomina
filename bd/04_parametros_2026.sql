-- =============================================================================
--  04_parametros_2026.sql · Valores legales vigentes en 2026
--  Cada valor trae su fuente. Cuando cambien (cada año), se agrega un año nuevo:
--  NO se toca el código del motor de cálculo (restricción R-01 del SRS).
-- =============================================================================

\connect nomina

INSERT INTO parametro_anual VALUES (
    2026,
    315.04,     -- salario mínimo general (CONASAMI, DOF 09-12-2025)
    440.87,     -- salario mínimo Zona Libre de la Frontera Norte
    48,         -- jornada máxima semanal 2026 (2.º transitorio, DOF 01-05-2026)
    9,          -- horas extra dobles por semana 2026 (4.º transitorio, DOF 01-05-2026)
    4,          -- horas que pueden exceder ese límite, pagadas al triple (art. 68 LFT)
    15.020,     -- subsidio para el empleo: % de la UMA mensual (decreto DOF 31-12-2025)
    11492.66,   -- ingreso mensual máximo para recibir subsidio
    25,         -- tope del SBC en UMA (art. 28 LSS)
    'CONASAMI DOF 09-12-2025; LFT reforma DOF 01-05-2026; decreto subsidio DOF 31-12-2025; art. 28 LSS'
);

INSERT INTO valor_uma VALUES
    ('2025-02-01', 113.14, 3439.46, 41273.52, 'INEGI, DOF 10-01-2025'),
    ('2026-02-01', 117.31, 3566.22, 42794.64, 'INEGI, DOF 09-01-2026');

-- Tarifa mensual art. 96 LISR, Anexo 8 de la RMF 2026 (DOF 28-12-2025)
INSERT INTO tarifa_isr (anio, limite_inferior, limite_superior, cuota_fija, porcentaje_excedente) VALUES
    (2026,      0.01,     844.59,      0.00,  1.92),
    (2026,    844.60,    7168.51,     16.22,  6.40),
    (2026,   7168.52,   12598.02,    420.95, 10.88),
    (2026,  12598.03,   14644.64,   1011.68, 16.00),
    (2026,  14644.65,   17533.64,   1339.14, 17.92),
    (2026,  17533.65,   35362.83,   1856.84, 21.36),
    (2026,  35362.84,   55736.68,   5665.16, 23.52),
    (2026,  55736.69,  106410.50,  10457.09, 30.00),
    (2026, 106410.51,  141880.66,  25659.23, 32.00),
    (2026, 141880.67,  425641.99,  37009.69, 34.00),
    (2026, 425642.00,       NULL, 133488.54, 35.00);

-- Cuotas IMSS e INFONAVIT 2026 (la de riesgo de trabajo es la prima de cada empresa)
INSERT INTO cuota_imss VALUES
    (2026, 'EYM_CUOTA_FIJA',       'UMA',            20.4000, 0.0000, 'Art. 106-I LSS + 19.º transitorio (13.9 + 10 x 0.65)'),
    (2026, 'EYM_EXCEDENTE',        'EXCEDENTE_3UMA',  1.1000, 0.4000, 'Art. 106-II LSS + 19.º transitorio (6 - 10 x 0.49; 2 - 10 x 0.16)'),
    (2026, 'EYM_PRESTACIONES_DINERO', 'SBC',          0.7000, 0.2500, 'Art. 107 LSS'),
    (2026, 'EYM_GASTOS_MEDICOS_PENSIONADOS', 'SBC',   1.0500, 0.3750, 'Art. 25 LSS'),
    (2026, 'INVALIDEZ_Y_VIDA',     'SBC',             1.7500, 0.6250, 'Art. 147 LSS'),
    (2026, 'GUARDERIAS',           'SBC',             1.0000, 0.0000, 'Art. 211 LSS'),
    (2026, 'RETIRO',               'SBC',             2.0000, 0.0000, 'Art. 168-I LSS'),
    (2026, 'CESANTIA_VEJEZ_OBRERO','SBC',             0.0000, 1.1250, 'Art. 168-II-b LSS'),
    (2026, 'INFONAVIT',            'SBC',             5.0000, 0.0000, 'Art. 29-II Ley del INFONAVIT');

-- Cesantía y vejez patronal 2026 (tabla del 2.º transitorio, DOF 16-12-2020; LSS pág. 153)
INSERT INTO cuota_cesantia VALUES
    (2026, 1, 1.00, 'SM',  3.150),
    (2026, 2, 1.50, 'UMA', 3.676),
    (2026, 3, 2.00, 'UMA', 4.851),
    (2026, 4, 2.50, 'UMA', 5.556),
    (2026, 5, 3.00, 'UMA', 6.026),
    (2026, 6, 3.50, 'UMA', 6.361),
    (2026, 7, 4.00, 'UMA', 6.613),
    (2026, 8, NULL, 'UMA', 7.513);

-- Descanso obligatorio 2026 (art. 74 LFT). No hay transmisión del Ejecutivo ni elección federal en 2026.
INSERT INTO dia_festivo (fecha, descripcion) VALUES
    ('2026-01-01', 'Año Nuevo'),
    ('2026-02-02', 'Día de la Constitución (primer lunes de febrero)'),
    ('2026-03-16', 'Natalicio de Benito Juárez (tercer lunes de marzo)'),
    ('2026-05-01', 'Día del Trabajo'),
    ('2026-09-16', 'Día de la Independencia'),
    ('2026-11-16', 'Revolución Mexicana (tercer lunes de noviembre)'),
    ('2026-12-25', 'Navidad');
