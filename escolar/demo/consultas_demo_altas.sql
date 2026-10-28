-- =============================================================================
--  Raya · Consultas de demostración: dar de alta cosas a mano, con SQL
--  Base: nomina (PostgreSQL)  ·  Usuario: postgres  ·  Se corre en DataGrip
--
--  Cuenta una historia completa: Teocintle abre una sucursal en Atlixco, crea el
--  puesto de repostero y contrata a un trabajador con todo lo que la ley pide.
--  Cada bloque es UNA instrucción: en DataGrip se pone el cursor dentro y se
--  pulsa Ctrl+Enter. El orden importa: cada alta usa lo que dio de alta la anterior.
--
--  Para repetir la demostración desde cero: deshacer_demo_altas.sql
--
--  Por qué no se escribe ningún id a mano (ni id_area, ni id_puesto...): los
--  genera la base (GENERATED ALWAYS AS IDENTITY). Se buscan por su llave natural
--  (la clave del área, el nombre del puesto, el número de empleado), que es lo que
--  una persona sí sabe.
-- =============================================================================


-- 0. ¿Quién hace los cambios? -------------------------------------------------
--    Los triggers de auditoría anotan en la bitácora quién movió cada renglón.
--    La aplicación pone aquí el usuario con sesión; a mano lo ponemos nosotros:
--    3 = rh@teocintle.example (Recursos Humanos).
SET raya.id_usuario = '3';

--    DataGrip abre la sesión en UTC (la zona de Java), no en la de México. La
--    fecha de la bitácora es TIMESTAMP sin zona: sin esta línea, lo dado de alta
--    aquí quedaría 6 horas "en el futuro" junto a lo que hizo la aplicación.
SET TIME ZONE 'America/Mexico_City';


-- 1. Alta de un ÁREA (una sucursal nueva) --------------------------------------
--    es_centro_costo se queda en su valor por omisión (true): Finanzas verá
--    su costo por separado en Reportes.
INSERT INTO area (id_empresa, clave, nombre)
VALUES (1, 'SAT', 'Sucursal Atlixco')
RETURNING *;


-- 2. Alta de un PUESTO con su rango de salario ---------------------------------
--    salario_minimo no puede ser menor al mínimo general 2026 (315.04) y el
--    máximo no puede ser menor al mínimo: lo cuidan los CHECK de la tabla.
INSERT INTO puesto (id_empresa, nombre, riesgo_puesto, salario_minimo, salario_maximo)
VALUES (1, 'Repostero', '02', 315.04, 520.00)
RETURNING *;


-- 3. Alta del EMPLEADO ---------------------------------------------------------
--    RFC, CURP y NSS traen su dígito verificador correcto (la aplicación lo
--    revisa; la base revisa el formato y que no se repitan).
--    El área, el puesto y el turno se buscan por su nombre.
INSERT INTO empleado (id_empresa, numero_empleado, nombre, primer_apellido, segundo_apellido,
                      rfc, curp, nss, fecha_nacimiento, sexo, correo, telefono, codigo_postal,
                      domicilio, estado_civil, fecha_ingreso, id_area, id_puesto, id_turno)
SELECT 1, 'T0042', 'MARTIN', 'SALAZAR', 'ROJAS',
       'SARM950720A71', 'SARM950720HPLLJR03', '43169509874', DATE '1995-07-20', 'H',
       'martin.salazar@teocintle.example', '2441234567', '74200',
       'Av. Independencia 25, Centro, Atlixco', 'CASADO', DATE '2026-10-28',
       (SELECT id_area   FROM area   WHERE id_empresa = 1 AND clave  = 'SAT'),
       (SELECT id_puesto FROM puesto WHERE id_empresa = 1 AND nombre = 'Repostero'),
       (SELECT id_turno  FROM turno  WHERE id_empresa = 1 AND nombre = 'Matutino')
RETURNING id_empleado, numero_empleado, nombre, primer_apellido, fecha_ingreso;


-- 4. Su CONTRATO (art. 35 LFT) -------------------------------------------------
--    01 = tiempo indeterminado · periodicidad 02 = semanal (catálogo del SAT).
INSERT INTO contrato (id_empleado, tipo_contrato, fecha_inicio, salario_diario, periodicidad_pago)
SELECT id_empleado, '01', DATE '2026-10-28', 380.00, '02'
FROM empleado WHERE id_empresa = 1 AND numero_empleado = 'T0042'
RETURNING id_contrato, tipo_contrato, salario_diario, periodicidad_pago;


-- 5. Su SALARIO en el historial ------------------------------------------------
--    El SDI (salario diario integrado) suma al salario la parte proporcional de
--    aguinaldo y prima vacacional: factor 1.0647 en el primer año. Es la base de
--    las cuotas del IMSS.
INSERT INTO historial_salario (id_empleado, vigente_desde, salario_diario, sdi, motivo, registrado_por)
SELECT id_empleado, DATE '2026-10-28', 380.00, round(380.00 * 1.0647, 2), 'Alta', 3
FROM empleado WHERE id_empresa = 1 AND numero_empleado = 'T0042'
RETURNING *;


-- 6. Su FORMA DE PAGO (la elige el trabajador, art. 101 LFT) -------------------
--    La CLABE debe empezar con la clave del banco (072 = Banorte): lo exige un
--    CHECK de la tabla, así que una CLABE de otro banco se rechaza.
INSERT INTO cuenta_pago (id_empleado, metodo, clave_banco, clabe, titular,
                         fecha_consentimiento, evidencia_consentimiento)
SELECT id_empleado, 'TRANSFERENCIA', '072', '072650098765432109', 'MARTIN SALAZAR ROJAS',
       DATE '2026-10-28', 'Formato FP-01 firmado en la contratación'
FROM empleado WHERE id_empresa = 1 AND numero_empleado = 'T0042'
RETURNING id_cuenta, metodo, clave_banco, clabe;


-- 7. Una INCIDENCIA: 2 horas extra --------------------------------------------
--    Entra como CAPTURADA; otra persona (no quien la capturó) la aprueba después.
INSERT INTO incidencia (id_empleado, clave_tipo, fecha, cantidad, descripcion, capturada_por)
SELECT id_empleado, 'HORAS_EXTRA', DATE '2026-10-29', 2, 'Pedido especial de roscas', 3
FROM empleado WHERE id_empresa = 1 AND numero_empleado = 'T0042'
RETURNING id_incidencia, clave_tipo, cantidad, estado;


-- 8. COMPROBAR: todo lo que se dio de alta, junto --------------------------------
SELECT e.numero_empleado,
       e.nombre || ' ' || e.primer_apellido AS trabajador,
       a.nombre  AS area,
       p.nombre  AS puesto,
       c.tipo_contrato,
       c.salario_diario,
       h.sdi,
       b.nombre_corto AS banco,
       cp.clabe,
       (SELECT count(*) FROM incidencia i WHERE i.id_empleado = e.id_empleado) AS incidencias
FROM empleado e
JOIN area a               ON a.id_area = e.id_area
JOIN puesto p             ON p.id_puesto = e.id_puesto
JOIN contrato c           ON c.id_empleado = e.id_empleado AND c.vigente
JOIN historial_salario h  ON h.id_empleado = e.id_empleado
JOIN cuenta_pago cp       ON cp.id_empleado = e.id_empleado AND cp.activa
LEFT JOIN banco b         ON b.clave = cp.clave_banco
WHERE e.numero_empleado = 'T0042';


-- 9. La BITÁCORA: quién dio de alta qué -----------------------------------------
--    La escriben los triggers solos; la aplicación (raya_app) no la puede borrar.
SELECT id_bitacora, tabla, id_registro, accion, id_usuario_app, usuario_bd, fecha
FROM bitacora_auditoria
ORDER BY id_bitacora DESC
LIMIT 10;


-- 10. Y lo que la base NO deja hacer ------------------------------------------
--     Estas dos DEBEN fallar: así se ve que las reglas viven en la base, no solo
--     en la aplicación.

-- 10a. Mismo RFC que el trabajador anterior -> viola UNIQUE (rfc)
INSERT INTO empleado (id_empresa, numero_empleado, nombre, primer_apellido, rfc, curp, nss,
                      fecha_nacimiento, sexo, correo, codigo_postal, fecha_ingreso, id_area, id_puesto, id_turno)
VALUES (1, 'T0043', 'OTRO', 'TRABAJADOR', 'SARM950720A71', 'OATR950720HPLTRB01', '43169509882',
        DATE '1995-07-20', 'H', 'otro@teocintle.example', '74200', DATE '2026-10-28', 1, 1, 1);

-- 10b. Un contrato con salario 0 -> viola CHECK (salario_diario > 0)
INSERT INTO contrato (id_empleado, tipo_contrato, fecha_inicio, salario_diario, periodicidad_pago)
SELECT id_empleado, '01', DATE '2026-11-01', 0, '02'
FROM empleado WHERE id_empresa = 1 AND numero_empleado = 'T0042';
