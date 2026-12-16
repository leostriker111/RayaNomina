-- =============================================================================
--  06_consultas.sql · Raya 3.0 · consultas de ejemplo sobre la base raya3
--  Cada consulta lleva su número, su título y su DESCRIPCIÓN (qué pregunta contesta).
--  Correr sobre la base con la demostración:  .\raya3\crear_base.ps1 -Demo
--      psql -U postgres -d raya3 -f raya3/bd/06_consultas.sql
--  El documento de Word toma de aquí cada consulta y pega su resultado.
-- =============================================================================

-- [1] Plantilla actual: cada empleado con su área y su puesto de hoy
-- Descripción: une empleado con su historial de puestos (ocupacion) y de ahí con puesto y
-- área. El puesto de HOY es el renglón del historial que no tiene fecha de fin. El nombre se
-- arma con sus tres partes (atributo compuesto); concat_ws salta el segundo apellido si no hay.
SELECT e.numero_empleado,
       concat_ws(' ', e.nombres, e.primer_apellido, e.segundo_apellido) AS nombre,
       a.nombre AS area, p.nombre AS puesto, e.salario_diario
  FROM empleado e
  JOIN ocupacion o ON o.id_empleado = e.id_empleado AND o.fecha_fin IS NULL
  JOIN puesto p    ON p.id_puesto = o.id_puesto
  JOIN area a      ON a.id_area = p.id_area
 WHERE e.estatus = 'ACTIVO'
 ORDER BY a.nombre, p.nombre, e.numero_empleado
 LIMIT 10;

-- [2] Historial de puestos: quién ha cambiado de puesto y cuándo
-- Descripción: la entidad débil OCUPACION guarda cada puesto que tuvo un empleado con su
-- fecha de inicio y de fin. Se listan solo los empleados con más de un renglón en su historial.
SELECT e.numero_empleado, e.nombres || ' ' || e.primer_apellido AS empleado,
       p.nombre AS puesto, o.fecha_inicio, coalesce(o.fecha_fin::text, 'hoy') AS hasta
  FROM ocupacion o
  JOIN empleado e ON e.id_empleado = o.id_empleado
  JOIN puesto p   ON p.id_puesto = o.id_puesto
 WHERE o.id_empleado IN (SELECT id_empleado FROM ocupacion GROUP BY id_empleado HAVING count(*) > 1)
 ORDER BY e.numero_empleado, o.fecha_inicio;

-- [3] Puestos por área: cuántos lo ocupan y qué prestaciones otorga
-- Descripción: relación directa área–puesto (1 a muchos) sin pasar por el empleado, y la
-- relación muchos a muchos puesto–prestación por medio de puesto_prestacion.
SELECT a.nombre AS area, p.nombre AS puesto, p.salario_minimo, p.salario_maximo,
       (SELECT count(*) FROM ocupacion o WHERE o.id_puesto = p.id_puesto AND o.fecha_fin IS NULL) AS empleados,
       string_agg(pr.nombre, ', ' ORDER BY pr.nombre) AS prestaciones
  FROM area a
  JOIN puesto p ON p.id_area = a.id_area
  LEFT JOIN puesto_prestacion pp ON pp.id_puesto = p.id_puesto
  LEFT JOIN prestacion pr        ON pr.id_prestacion = pp.id_prestacion
 GROUP BY a.nombre, p.id_puesto
 ORDER BY a.nombre, p.nombre;

-- [4] Nómina de la semana 49 por área
-- Descripción: suma lo que se pagó en la semana 49 de 2026 agrupado por área. El área sale
-- del puesto que el empleado tenía EN ESA SEMANA (no el de hoy), gracias al historial.
SELECT a.nombre AS area, count(*) AS pagos,
       sum(g.total_percepciones) AS percepciones, sum(g.total_deducciones) AS deducciones,
       sum(g.neto) AS neto
  FROM pago g
  JOIN periodo pe  ON pe.id_periodo = g.id_periodo
  JOIN ocupacion o ON o.id_empleado = g.id_empleado
                  AND o.fecha_inicio <= pe.fecha_fin AND (o.fecha_fin IS NULL OR o.fecha_fin >= pe.fecha_inicio)
  JOIN puesto p    ON p.id_puesto = o.id_puesto
  JOIN area a      ON a.id_area = p.id_area
 WHERE pe.anio = 2026 AND pe.numero = 49
 GROUP BY a.nombre
 ORDER BY neto DESC;

-- [5] El pago de un empleado, renglón por renglón
-- Descripción: el PAGO (antes "recibo") de E0010 en la semana 49 con su DETALLE: cada
-- concepto con su importe y la explicación de la cuenta que lo produjo.
SELECT c.tipo, c.nombre AS concepto, d.importe, d.explicacion
  FROM detalle_pago d
  JOIN concepto c ON c.clave = d.clave_concepto
  JOIN pago g     ON g.id_pago = d.id_pago
  JOIN periodo pe ON pe.id_periodo = g.id_periodo
  JOIN empleado e ON e.id_empleado = g.id_empleado
 WHERE e.numero_empleado = 'E0010' AND pe.anio = 2026 AND pe.numero = 49
 ORDER BY c.tipo DESC, d.importe DESC;

-- [6] Incidencias capturadas por empleado y semana
-- Descripción: la entidad débil INCIDENCIA (una por empleado, día y tipo) resumida por
-- semana ISO con FILTER: cuántas faltas, días de incapacidad y horas extra tuvo cada quien.
SELECT e.numero_empleado, extract(week FROM i.fecha)::int AS semana,
       count(*) FILTER (WHERE i.tipo = 'FALTA') AS faltas,
       count(*) FILTER (WHERE i.tipo = 'INCAPACIDAD') AS incapacidades,
       coalesce(sum(i.cantidad) FILTER (WHERE i.tipo = 'HORAS_EXTRA'), 0) AS horas_extra
  FROM incidencia i
  JOIN empleado e ON e.id_empleado = i.id_empleado
 GROUP BY e.numero_empleado, semana
 ORDER BY semana, e.numero_empleado;

-- [7] Atributos compuestos: nombres largos, un solo apellido y cumpleaños del mes
-- Descripción: como el nombre está en partes, se puede preguntar por cada parte; y de la
-- fecha (que no se parte en columnas) se saca el mes y la edad con EXTRACT y age().
SELECT e.numero_empleado, e.nombres, e.primer_apellido,
       coalesce(e.segundo_apellido, '(sin segundo apellido)') AS segundo_apellido,
       e.municipio || ', ' || e.entidad AS vive_en,
       extract(year FROM age(DATE '2026-12-11', e.fecha_nacimiento))::int AS edad
  FROM empleado e
 WHERE e.segundo_apellido IS NULL
    OR array_length(string_to_array(e.nombres, ' '), 1) > 2
    OR extract(month FROM e.fecha_nacimiento) = 12
 ORDER BY e.numero_empleado;

-- [8] Usuarios del sistema: su rol, sus permisos y si también son empleados
-- Descripción: el esquema seguridad aparte de la nómina. rol y permiso se unen por
-- rol_permiso (muchos a muchos); usuario se liga a empleado solo si también trabaja ahí.
SELECT u.correo, r.nombre AS rol,
       string_agg(rp.clave_permiso, ', ' ORDER BY rp.clave_permiso) AS permisos,
       coalesce(e.numero_empleado, '—') AS es_empleado
  FROM seguridad.usuario u
  JOIN seguridad.rol r              ON r.id_rol = u.id_rol
  JOIN seguridad.rol_permiso rp     ON rp.id_rol = r.id_rol
  LEFT JOIN empleado e              ON e.id_empleado = u.id_empleado
 GROUP BY u.id_usuario, r.nombre, e.numero_empleado
 ORDER BY u.id_usuario;

-- [9] Empleados que ganan fuera del tabulador de su puesto
-- Descripción: compara el salario diario de cada empleado activo contra el mínimo y el
-- máximo de su puesto actual. Sirve a RH para revisar sueldos (si sale vacía, todos están bien).
SELECT e.numero_empleado, p.nombre AS puesto, e.salario_diario, p.salario_minimo, p.salario_maximo
  FROM empleado e
  JOIN ocupacion o ON o.id_empleado = e.id_empleado AND o.fecha_fin IS NULL
  JOIN puesto p    ON p.id_puesto = o.id_puesto
 WHERE e.estatus = 'ACTIVO'
   AND (e.salario_diario < p.salario_minimo OR e.salario_diario > p.salario_maximo)
 ORDER BY e.numero_empleado;
