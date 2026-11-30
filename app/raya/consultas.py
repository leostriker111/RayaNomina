"""
TODAS las consultas SQL de Raya, cada una en una cadena de texto con nombre.

Por qué así: para saber qué le pide la aplicación a la base basta buscar aquí el nombre
(Ctrl+F "INSERTAR_EMPLEADO") y leer el SQL tal cual se manda. No hay SQL armado con
pedazos ni escondido en otros archivos.

Los valores van como %(nombre)s y psycopg los pasa por separado. NUNCA se pegan con +
o f-strings dentro del SQL: así se evita la inyección de SQL (alguien que escribe
'; DROP TABLE empleado; -- en un campo).

Orden: acceso, catálogos, empleados, descuentos, incidencias, semanas, recibos, consultas útiles.
"""

# =============================================================================
#  Acceso (seguridad.py)
# =============================================================================

USUARIO_POR_CORREO = """
    SELECT id_usuario, nombre, correo, hash_contrasena, rol, activo, intentos_fallidos,
           bloqueado_hasta, id_empleado, hash_codigo, codigo_vence_en,
           coalesce(bloqueado_hasta > now(), FALSE) AS esta_bloqueado,     -- se compara con el reloj de la BASE
           coalesce(codigo_vence_en > now(), FALSE) AS codigo_vigente
    FROM usuario
    WHERE correo = %(correo)s
"""

# Suma un intento fallido; al quinto bloquea 15 minutos (todo en una sola sentencia)
REGISTRAR_INTENTO_FALLIDO = """
    UPDATE usuario
    SET intentos_fallidos = intentos_fallidos + 1,
        bloqueado_hasta = CASE WHEN intentos_fallidos + 1 >= 5
                               THEN now() + interval '15 minutes'
                               ELSE bloqueado_hasta END
    WHERE id_usuario = %(id_usuario)s
    RETURNING intentos_fallidos, bloqueado_hasta
"""

REGISTRAR_ENTRADA_CORRECTA = """
    UPDATE usuario SET intentos_fallidos = 0, bloqueado_hasta = NULL
    WHERE id_usuario = %(id_usuario)s
"""

GUARDAR_CODIGO_DE_RECUPERACION = """
    UPDATE usuario SET hash_codigo = %(hash_codigo)s, codigo_vence_en = now() + interval '15 minutes'
    WHERE id_usuario = %(id_usuario)s
"""

CAMBIAR_CONTRASENA = """
    UPDATE usuario
    SET hash_contrasena = %(hash_contrasena)s, hash_codigo = NULL, codigo_vence_en = NULL,
        intentos_fallidos = 0, bloqueado_hasta = NULL
    WHERE id_usuario = %(id_usuario)s
"""

INSERTAR_USUARIO = """
    INSERT INTO usuario (correo, nombre, hash_contrasena, rol, id_empleado)
    VALUES (%(correo)s, %(nombre)s, %(hash_contrasena)s, %(rol)s, %(id_empleado)s)
    RETURNING id_usuario
"""

USUARIO_DE_EMPLEADO = """
    SELECT id_usuario, correo, rol FROM usuario WHERE id_empleado = %(id_empleado)s
"""

# =============================================================================
#  Catálogos
# =============================================================================

LISTAR_AREAS = "SELECT id_area, nombre FROM area ORDER BY nombre"
LISTAR_PUESTOS = "SELECT id_puesto, nombre, salario_minimo, salario_maximo FROM puesto ORDER BY nombre"
PUESTO_POR_ID = "SELECT id_puesto, nombre, salario_minimo, salario_maximo FROM puesto WHERE id_puesto = %(id_puesto)s"

# =============================================================================
#  Empleados (empleados.py)
# =============================================================================

# texto = '' trae a todos; si no, busca en nombre, número o RFC
LISTAR_EMPLEADOS = """
    SELECT id_empleado, numero_empleado, nombre_completo, area, puesto, salario_diario,
           forma_pago, estatus, sindicalizado
    FROM v_empleado
    WHERE (%(texto)s = '' OR nombre_completo ILIKE '%%' || %(texto)s || '%%'
                          OR numero_empleado ILIKE '%%' || %(texto)s || '%%'
                          OR rfc ILIKE '%%' || %(texto)s || '%%')
      AND (%(solo_activos)s = FALSE OR estatus = 'ACTIVO')
    ORDER BY numero_empleado
"""

EMPLEADO_POR_ID = "SELECT * FROM empleado WHERE id_empleado = %(id_empleado)s"

POSIBLES_JEFES = """
    SELECT id_empleado, numero_empleado || ' · ' || nombre || ' ' || apellidos AS etiqueta
    FROM empleado WHERE estatus = 'ACTIVO' ORDER BY numero_empleado
"""

SIGUIENTE_NUMERO_DE_EMPLEADO = """
    SELECT 'E' || lpad((coalesce(max(substr(numero_empleado, 2)::INTEGER), 0) + 1)::TEXT, 4, '0') AS numero
    FROM empleado
"""

INSERTAR_EMPLEADO = """
    INSERT INTO empleado (numero_empleado, nombre, apellidos, rfc, curp, nss, correo, fecha_ingreso,
                          salario_diario, sindicalizado, forma_pago, clabe, id_jefe, id_area, id_puesto)
    VALUES (%(numero_empleado)s, %(nombre)s, %(apellidos)s, %(rfc)s, %(curp)s, %(nss)s, %(correo)s,
            %(fecha_ingreso)s, %(salario_diario)s, %(sindicalizado)s, %(forma_pago)s, %(clabe)s,
            %(id_jefe)s, %(id_area)s, %(id_puesto)s)
    RETURNING id_empleado
"""

ACTUALIZAR_EMPLEADO = """
    UPDATE empleado
    SET nombre = %(nombre)s, apellidos = %(apellidos)s, rfc = %(rfc)s, curp = %(curp)s, nss = %(nss)s,
        correo = %(correo)s, fecha_ingreso = %(fecha_ingreso)s, salario_diario = %(salario_diario)s,
        sindicalizado = %(sindicalizado)s, forma_pago = %(forma_pago)s, clabe = %(clabe)s,
        id_jefe = %(id_jefe)s, id_area = %(id_area)s, id_puesto = %(id_puesto)s
    WHERE id_empleado = %(id_empleado)s
"""

# Baja lógica: el empleado nunca se borra (sus recibos son evidencia legal)
DAR_DE_BAJA = """
    UPDATE empleado SET estatus = 'BAJA', fecha_baja = %(fecha_baja)s
    WHERE id_empleado = %(id_empleado)s AND estatus = 'ACTIVO'
"""

# Al dar de baja se dejan de cobrar sus descuentos (ya no tendrá recibos)
CANCELAR_DESCUENTOS_DE_EMPLEADO = "UPDATE descuento SET activo = FALSE WHERE id_empleado = %(id_empleado)s AND activo"

# =============================================================================
#  Descuentos fijos
# =============================================================================

DESCUENTOS_DE_EMPLEADO = """
    SELECT id_descuento, tipo, monto_semanal, monto_total, cobrado, saldo, activo
    FROM v_saldo_descuento
    WHERE id_empleado = %(id_empleado)s
    ORDER BY activo DESC, id_descuento
"""

INSERTAR_DESCUENTO = """
    INSERT INTO descuento (tipo, monto_semanal, monto_total, id_empleado)
    VALUES (%(tipo)s, %(monto_semanal)s, %(monto_total)s, %(id_empleado)s)
    RETURNING id_descuento
"""

CANCELAR_DESCUENTO = "UPDATE descuento SET activo = FALSE WHERE id_descuento = %(id_descuento)s"

# Los activos con lo que les falta (saldo NULL = no tiene fin)
DESCUENTOS_ACTIVOS = """
    SELECT id_descuento, id_empleado, tipo, monto_semanal, saldo
    FROM v_saldo_descuento
    WHERE activo
"""

# Al pagar una semana: los préstamos que ya llegaron a cero se apagan solos
APAGAR_DESCUENTOS_LIQUIDADOS = """
    UPDATE descuento SET activo = FALSE
    WHERE activo AND id_descuento IN (SELECT id_descuento FROM v_saldo_descuento WHERE saldo <= 0)
"""

# =============================================================================
#  Incidencias (incidencias.py)
# =============================================================================

INCIDENCIAS_DE_LA_SEMANA = """
    SELECT i.id_incidencia, e.numero_empleado, e.nombre || ' ' || e.apellidos AS empleado,
           i.tipo, i.cantidad, i.estado, i.comentario,
           c.nombre AS capturo, r.nombre AS reviso, i.id_usuario_captura
    FROM incidencia i
    JOIN empleado e     ON e.id_empleado = i.id_empleado
    JOIN usuario c      ON c.id_usuario = i.id_usuario_captura
    LEFT JOIN usuario r ON r.id_usuario = i.id_usuario_revisa
    WHERE i.id_periodo = %(id_periodo)s
    ORDER BY e.numero_empleado, i.tipo
"""

# Una incidencia por tipo y semana: si ya existía, se corrige y vuelve a quedar por revisar.
# Si RH ya la APROBÓ no se toca (no regresa nada): para corregirla, RH primero la rechaza.
CAPTURAR_INCIDENCIA = """
    INSERT INTO incidencia (tipo, cantidad, id_usuario_captura, id_empleado, id_periodo)
    VALUES (%(tipo)s, %(cantidad)s, %(id_usuario)s, %(id_empleado)s, %(id_periodo)s)
    ON CONFLICT (id_empleado, id_periodo, tipo) DO UPDATE
    SET cantidad = EXCLUDED.cantidad, estado = 'CAPTURADA', comentario = NULL,
        id_usuario_captura = EXCLUDED.id_usuario_captura, id_usuario_revisa = NULL,
        capturada_en = now()
    WHERE incidencia.estado <> 'APROBADA'
    RETURNING id_incidencia
"""

APROBAR_INCIDENCIA = """
    UPDATE incidencia SET estado = 'APROBADA', id_usuario_revisa = %(id_usuario)s, comentario = NULL
    WHERE id_incidencia = %(id_incidencia)s
"""

RECHAZAR_INCIDENCIA = """
    UPDATE incidencia SET estado = 'RECHAZADA', id_usuario_revisa = %(id_usuario)s, comentario = %(comentario)s
    WHERE id_incidencia = %(id_incidencia)s
"""

# Solo quien la capturó, y solo si nadie la ha revisado
BORRAR_INCIDENCIA = """
    DELETE FROM incidencia
    WHERE id_incidencia = %(id_incidencia)s AND estado = 'CAPTURADA' AND id_usuario_captura = %(id_usuario)s
"""

CONTAR_INCIDENCIAS_SIN_REVISAR = """
    SELECT count(*) FROM incidencia WHERE id_periodo = %(id_periodo)s AND estado = 'CAPTURADA'
"""

# Lo aprobado de la semana, ya sumado por empleado (una fila por empleado)
INCIDENCIAS_APROBADAS_POR_EMPLEADO = """
    SELECT id_empleado,
           coalesce(sum(cantidad) FILTER (WHERE tipo = 'FALTA'), 0)       AS faltas,
           coalesce(sum(cantidad) FILTER (WHERE tipo = 'INCAPACIDAD'), 0) AS incapacidad,
           coalesce(sum(cantidad) FILTER (WHERE tipo = 'HORAS_EXTRA'), 0) AS horas_extra
    FROM incidencia
    WHERE id_periodo = %(id_periodo)s AND estado = 'APROBADA'
    GROUP BY id_empleado
"""

# =============================================================================
#  Semanas (nomina.py)
# =============================================================================

LISTAR_SEMANAS = """
    SELECT p.id_periodo, p.anio, p.numero, p.fecha_inicio, p.fecha_fin, p.fecha_pago, p.estado,
           p.motivo_rechazo, count(r.id_recibo) AS recibos, coalesce(sum(r.neto), 0) AS neto
    FROM periodo p LEFT JOIN recibo r ON r.id_periodo = p.id_periodo
    GROUP BY p.id_periodo
    ORDER BY p.fecha_inicio DESC
"""

SEMANA_POR_ID = "SELECT * FROM periodo WHERE id_periodo = %(id_periodo)s"
ULTIMA_SEMANA = "SELECT * FROM periodo ORDER BY fecha_inicio DESC LIMIT 1"
SEMANA_ABIERTA = "SELECT * FROM periodo WHERE estado = 'ABIERTO' ORDER BY fecha_inicio LIMIT 1"

ABRIR_SEMANA = """
    INSERT INTO periodo (anio, numero, fecha_inicio, fecha_fin, fecha_pago)
    VALUES (%(anio)s, %(numero)s, %(fecha_inicio)s, %(fecha_fin)s, %(fecha_pago)s)
    RETURNING id_periodo
"""

# Quién entra al cálculo: activos que ya habían ingresado antes de que acabara la semana
EMPLEADOS_PARA_CALCULAR = """
    SELECT id_empleado, numero_empleado, nombre || ' ' || apellidos AS nombre, salario_diario, fecha_ingreso, sindicalizado
    FROM empleado
    WHERE estatus = 'ACTIVO' AND fecha_ingreso <= %(fecha_fin)s
    ORDER BY numero_empleado
"""

BORRAR_RENGLONES_DE_LA_SEMANA = """
    DELETE FROM desglose WHERE id_recibo IN (SELECT id_recibo FROM recibo WHERE id_periodo = %(id_periodo)s)
"""
BORRAR_RECIBOS_DE_LA_SEMANA = "DELETE FROM recibo WHERE id_periodo = %(id_periodo)s"

INSERTAR_RECIBO = """
    INSERT INTO recibo (dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto,
                        id_empleado, id_periodo)
    VALUES (%(dias_pagados)s, %(salario_diario)s, %(sbc)s, %(total_percepciones)s, %(total_deducciones)s,
            %(neto)s, %(id_empleado)s, %(id_periodo)s)
    RETURNING id_recibo
"""

INSERTAR_RENGLON = """
    INSERT INTO desglose (id_recibo, clave_concepto, importe, importe_exento, detalle, id_descuento)
    VALUES (%(id_recibo)s, %(clave)s, %(importe)s, %(exento)s, %(detalle)s, %(id_descuento)s)
"""

MARCAR_CALCULADA = "UPDATE periodo SET estado = 'CALCULADO', motivo_rechazo = NULL WHERE id_periodo = %(id_periodo)s"
REABRIR_SEMANA = "UPDATE periodo SET estado = 'ABIERTO', motivo_rechazo = %(motivo)s WHERE id_periodo = %(id_periodo)s"
AUTORIZAR_SEMANA = """
    UPDATE periodo SET estado = 'AUTORIZADO', autorizado_en = now(), id_usuario = %(id_usuario)s
    WHERE id_periodo = %(id_periodo)s
"""
MARCAR_PAGADA = "UPDATE periodo SET estado = 'PAGADO' WHERE id_periodo = %(id_periodo)s"

TIMBRAR_RECIBO = """
    UPDATE recibo SET uuid_timbre = %(uuid)s, timbrado_en = now() WHERE id_recibo = %(id_recibo)s
"""

# =============================================================================
#  Recibos
# =============================================================================

RECIBOS_DE_LA_SEMANA = """
    SELECT r.id_recibo, e.numero_empleado, e.nombre || ' ' || e.apellidos AS empleado, a.nombre AS area,
           r.dias_pagados, r.total_percepciones, r.total_deducciones, r.neto, r.uuid_timbre,
           e.forma_pago, e.clabe, e.correo
    FROM recibo r
    JOIN empleado e ON e.id_empleado = r.id_empleado
    JOIN area a     ON a.id_area = e.id_area
    WHERE r.id_periodo = %(id_periodo)s
    ORDER BY e.numero_empleado
"""

RENGLONES_DEL_RECIBO = """
    SELECT tipo, clave, nombre, clave_sat, importe, importe_exento, importe_gravado, detalle
    FROM v_recibo_detalle
    WHERE id_recibo = %(id_recibo)s
    ORDER BY tipo DESC, clave <> 'SUELDO', clave          -- percepciones primero, el sueldo arriba
"""

RECIBO_COMPLETO = """
    SELECT r.*, p.anio, p.numero, p.fecha_inicio, p.fecha_fin, p.fecha_pago, p.estado,
           e.numero_empleado, e.nombre || ' ' || e.apellidos AS empleado, e.rfc, e.curp, e.nss,
           e.forma_pago, e.clabe, a.nombre AS area, pu.nombre AS puesto
    FROM recibo r
    JOIN periodo p  ON p.id_periodo = r.id_periodo
    JOIN empleado e ON e.id_empleado = r.id_empleado
    JOIN area a     ON a.id_area = e.id_area
    JOIN puesto pu  ON pu.id_puesto = e.id_puesto
    WHERE r.id_recibo = %(id_recibo)s
"""

# Solo semanas pagadas: un empleado no ve un recibo que todavía puede cambiar
MIS_RECIBOS = """
    SELECT r.id_recibo, p.anio, p.numero, p.fecha_inicio, p.fecha_fin, p.fecha_pago,
           r.total_percepciones, r.total_deducciones, r.neto, r.uuid_timbre
    FROM recibo r JOIN periodo p ON p.id_periodo = r.id_periodo
    WHERE r.id_empleado = %(id_empleado)s AND p.estado = 'PAGADO'
    ORDER BY p.fecha_inicio DESC
"""

NOMINA_POR_AREA = """
    SELECT area, empleados, percepciones, deducciones, neto
    FROM v_nomina_por_area WHERE id_periodo = %(id_periodo)s ORDER BY area
"""

# =============================================================================
#  Consultas útiles (pantalla "Consultas" y bd/06_consultas_utiles.sql)
#  Cada una: (título, para qué sirve, SQL). Solo leen; no cambian nada.
# =============================================================================

CONSULTAS_UTILES = [
    ("Plantilla activa por área",
     "Cuánta gente hay en cada área y cuánto suman sus salarios diarios. Para planear turnos o presupuesto.",
     """SELECT a.nombre AS area, count(*) AS empleados, sum(e.salario_diario) AS suma_salarios_diarios
FROM empleado e JOIN area a ON a.id_area = e.id_area
WHERE e.estatus = 'ACTIVO'
GROUP BY a.nombre ORDER BY empleados DESC"""),

    ("Salarios fuera del tabulador",
     "Empleados cuyo salario no cae en el rango de su puesto. Para revisarlos antes de un aumento.",
     """SELECT e.numero_empleado, e.nombre || ' ' || e.apellidos AS empleado, p.nombre AS puesto,
       e.salario_diario, p.salario_minimo, p.salario_maximo
FROM empleado e JOIN puesto p ON p.id_puesto = e.id_puesto
WHERE e.estatus = 'ACTIVO'
  AND (e.salario_diario < p.salario_minimo OR e.salario_diario > p.salario_maximo)"""),

    ("Quién reporta a quién",
     "El organigrama: cada empleado con su jefe directo (relación recursiva). Para saber a quién avisar.",
     """SELECT j.nombre || ' ' || j.apellidos AS jefe, e.nombre || ' ' || e.apellidos AS empleado
FROM empleado e LEFT JOIN empleado j ON j.id_empleado = e.id_jefe
WHERE e.estatus = 'ACTIVO'
ORDER BY jefe NULLS FIRST, empleado"""),

    ("Costo de cada semana",
     "Percepciones, deducciones y neto de cada semana. Para comparar semanas o preparar el flujo de caja.",
     """SELECT p.anio, p.numero, p.estado, count(r.id_recibo) AS recibos,
       sum(r.total_percepciones) AS percepciones, sum(r.total_deducciones) AS deducciones, sum(r.neto) AS neto
FROM periodo p LEFT JOIN recibo r ON r.id_periodo = p.id_periodo
GROUP BY p.id_periodo ORDER BY p.fecha_inicio DESC"""),

    ("Horas extra del año por empleado",
     "Quién trabaja más tiempo extra. Para detectar falta de personal o abusos del límite legal.",
     """SELECT e.nombre || ' ' || e.apellidos AS empleado, sum(i.cantidad) AS horas_extra, count(*) AS semanas
FROM incidencia i JOIN empleado e ON e.id_empleado = i.id_empleado
WHERE i.tipo = 'HORAS_EXTRA' AND i.estado = 'APROBADA'
GROUP BY e.id_empleado ORDER BY horas_extra DESC"""),

    ("Faltas e incapacidades del año",
     "Ausencias aprobadas por empleado. Para el expediente o para hablar con quien falta seguido.",
     """SELECT e.nombre || ' ' || e.apellidos AS empleado,
       coalesce(sum(i.cantidad) FILTER (WHERE i.tipo = 'FALTA'), 0) AS faltas,
       coalesce(sum(i.cantidad) FILTER (WHERE i.tipo = 'INCAPACIDAD'), 0) AS dias_incapacidad
FROM incidencia i JOIN empleado e ON e.id_empleado = i.id_empleado
WHERE i.tipo IN ('FALTA', 'INCAPACIDAD') AND i.estado = 'APROBADA'
GROUP BY e.id_empleado ORDER BY faltas DESC"""),

    ("Préstamos y créditos con saldo",
     "Qué debe cada quien y cuánto lleva pagado (el saldo se calcula, no se guarda). Para finanzas.",
     """SELECT e.nombre || ' ' || e.apellidos AS empleado, s.tipo, s.monto_semanal, s.monto_total, s.cobrado, s.saldo
FROM v_saldo_descuento s JOIN empleado e ON e.id_empleado = s.id_empleado
WHERE s.activo ORDER BY s.tipo, empleado"""),

    ("ISR e IMSS retenidos por semana",
     "Lo que se retuvo y se debe enterar al SAT y al IMSS. Para las declaraciones mensuales.",
     """SELECT p.anio, p.numero,
       sum(d.importe) FILTER (WHERE d.clave_concepto = 'ISR')  AS isr,
       sum(d.importe) FILTER (WHERE d.clave_concepto = 'IMSS') AS imss
FROM desglose d JOIN recibo r ON r.id_recibo = d.id_recibo JOIN periodo p ON p.id_periodo = r.id_periodo
WHERE p.estado = 'PAGADO'
GROUP BY p.id_periodo ORDER BY p.fecha_inicio DESC"""),

    ("Cambios de salario (bitácora)",
     "Cada vez que cambió un salario: antes, después, quién y cuándo. Para una auditoría o una aclaración.",
     """SELECT b.fecha, b.id_registro AS id_empleado, b.despues ->> 'nombre' AS nombre,
       b.antes ->> 'salario_diario' AS salario_antes, b.despues ->> 'salario_diario' AS salario_despues,
       u.nombre AS quien
FROM bitacora b LEFT JOIN usuario u ON u.id_usuario = b.id_usuario_app
WHERE b.tabla = 'empleado' AND b.accion = 'CAMBIO'
  AND b.antes ->> 'salario_diario' IS DISTINCT FROM b.despues ->> 'salario_diario'
ORDER BY b.fecha DESC"""),

    ("Últimos movimientos (bitácora)",
     "Las 50 operaciones más recientes en tablas sensibles. Para saber qué pasó hoy.",
     """SELECT b.fecha, b.tabla, b.accion, b.id_registro, coalesce(u.nombre, b.usuario_bd) AS quien
FROM bitacora b LEFT JOIN usuario u ON u.id_usuario = b.id_usuario_app
ORDER BY b.fecha DESC LIMIT 50"""),

    ("Usuarios bloqueados o con intentos fallidos",
     "Cuentas que alguien intentó abrir con contraseña equivocada. Para seguridad.",
     """SELECT correo, nombre, rol, intentos_fallidos, bloqueado_hasta
FROM usuario WHERE intentos_fallidos > 0 OR bloqueado_hasta > now()
ORDER BY intentos_fallidos DESC"""),

    ("Empleados sin acceso al sistema",
     "Trabajadores activos que todavía no pueden ver sus recibos. Para darles usuario.",
     """SELECT e.numero_empleado, e.nombre || ' ' || e.apellidos AS empleado, e.correo
FROM empleado e LEFT JOIN usuario u ON u.id_empleado = e.id_empleado
WHERE e.estatus = 'ACTIVO' AND u.id_usuario IS NULL ORDER BY e.numero_empleado"""),
]
