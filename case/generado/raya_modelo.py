"""
raya_logico - clases de datos y consultas SQL.
Generado por brModelo (edicion CASE). Cada consulta es una cadena de texto con nombre:
se busca por su nombre (Ctrl+F) y se ejecuta con psycopg:

    with conexion.cursor() as cur:
        cur.execute(BUSCAR_EMPLEADO, {"id_empleado": 7})
"""
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal


# ============================================================================
# area
# ============================================================================

@dataclass
class Area:
    id_area: int
    nombre: str

INSERTAR_AREA = """
    INSERT INTO area (nombre)
    VALUES (%(nombre)s)
    RETURNING id_area
"""

BUSCAR_AREA = """
    SELECT * FROM area WHERE id_area = %(id_area)s
"""

ACTUALIZAR_AREA = """
    UPDATE area SET
        nombre = %(nombre)s
    WHERE id_area = %(id_area)s
"""

BORRAR_AREA = """
    DELETE FROM area WHERE id_area = %(id_area)s
"""

LISTAR_AREA = """
    SELECT * FROM area ORDER BY id_area
"""

# ============================================================================
# puesto
# ============================================================================

@dataclass
class Puesto:
    id_puesto: int
    nombre: str
    salario_minimo: Decimal
    salario_maximo: Decimal

INSERTAR_PUESTO = """
    INSERT INTO puesto (nombre, salario_minimo, salario_maximo)
    VALUES (%(nombre)s, %(salario_minimo)s, %(salario_maximo)s)
    RETURNING id_puesto
"""

BUSCAR_PUESTO = """
    SELECT * FROM puesto WHERE id_puesto = %(id_puesto)s
"""

ACTUALIZAR_PUESTO = """
    UPDATE puesto SET
        nombre = %(nombre)s,
        salario_minimo = %(salario_minimo)s,
        salario_maximo = %(salario_maximo)s
    WHERE id_puesto = %(id_puesto)s
"""

BORRAR_PUESTO = """
    DELETE FROM puesto WHERE id_puesto = %(id_puesto)s
"""

LISTAR_PUESTO = """
    SELECT * FROM puesto ORDER BY id_puesto
"""

# ============================================================================
# empleado
# ============================================================================

@dataclass
class Empleado:
    id_empleado: int
    numero_empleado: str
    nombre: str
    apellidos: str
    rfc: str
    curp: str
    nss: str
    correo: str
    fecha_ingreso: date
    salario_diario: Decimal
    sindicalizado: bool
    forma_pago: str
    estatus: str
    id_area: int
    id_puesto: int
    clabe: str | None = None
    fecha_baja: date | None = None
    id_jefe: int | None = None

INSERTAR_EMPLEADO = """
    INSERT INTO empleado (numero_empleado, nombre, apellidos, rfc, curp, nss, correo, fecha_ingreso, salario_diario, sindicalizado, forma_pago, clabe, estatus, fecha_baja, id_jefe, id_area, id_puesto)
    VALUES (%(numero_empleado)s, %(nombre)s, %(apellidos)s, %(rfc)s, %(curp)s, %(nss)s, %(correo)s, %(fecha_ingreso)s, %(salario_diario)s, %(sindicalizado)s, %(forma_pago)s, %(clabe)s, %(estatus)s, %(fecha_baja)s, %(id_jefe)s, %(id_area)s, %(id_puesto)s)
    RETURNING id_empleado
"""

BUSCAR_EMPLEADO = """
    SELECT * FROM empleado WHERE id_empleado = %(id_empleado)s
"""

ACTUALIZAR_EMPLEADO = """
    UPDATE empleado SET
        numero_empleado = %(numero_empleado)s,
        nombre = %(nombre)s,
        apellidos = %(apellidos)s,
        rfc = %(rfc)s,
        curp = %(curp)s,
        nss = %(nss)s,
        correo = %(correo)s,
        fecha_ingreso = %(fecha_ingreso)s,
        salario_diario = %(salario_diario)s,
        sindicalizado = %(sindicalizado)s,
        forma_pago = %(forma_pago)s,
        clabe = %(clabe)s,
        estatus = %(estatus)s,
        fecha_baja = %(fecha_baja)s,
        id_jefe = %(id_jefe)s,
        id_area = %(id_area)s,
        id_puesto = %(id_puesto)s
    WHERE id_empleado = %(id_empleado)s
"""

BORRAR_EMPLEADO = """
    DELETE FROM empleado WHERE id_empleado = %(id_empleado)s
"""

LISTAR_EMPLEADO = """
    SELECT * FROM empleado ORDER BY id_empleado
"""

# empleado con los datos de su empleado (JOIN por la llave foranea)
LISTAR_EMPLEADO_CON_EMPLEADO_POR_ID_JEFE = """
    SELECT t.*, d.*
    FROM empleado t
    LEFT JOIN empleado d ON d.id_empleado = t.id_jefe
"""

# empleado con los datos de su area (JOIN por la llave foranea)
LISTAR_EMPLEADO_CON_AREA_POR_ID_AREA = """
    SELECT t.*, d.*
    FROM empleado t
    JOIN area d ON d.id_area = t.id_area
"""

# empleado con los datos de su puesto (JOIN por la llave foranea)
LISTAR_EMPLEADO_CON_PUESTO_POR_ID_PUESTO = """
    SELECT t.*, d.*
    FROM empleado t
    JOIN puesto d ON d.id_puesto = t.id_puesto
"""

# ============================================================================
# usuario
# ============================================================================

@dataclass
class Usuario:
    id_usuario: int
    correo: str
    nombre: str
    hash_contrasena: str
    rol: str
    activo: bool
    intentos_fallidos: int
    bloqueado_hasta: datetime | None = None
    hash_codigo: str | None = None
    codigo_vence_en: datetime | None = None
    id_empleado: int | None = None

INSERTAR_USUARIO = """
    INSERT INTO usuario (correo, nombre, hash_contrasena, rol, activo, intentos_fallidos, bloqueado_hasta, hash_codigo, codigo_vence_en, id_empleado)
    VALUES (%(correo)s, %(nombre)s, %(hash_contrasena)s, %(rol)s, %(activo)s, %(intentos_fallidos)s, %(bloqueado_hasta)s, %(hash_codigo)s, %(codigo_vence_en)s, %(id_empleado)s)
    RETURNING id_usuario
"""

BUSCAR_USUARIO = """
    SELECT * FROM usuario WHERE id_usuario = %(id_usuario)s
"""

ACTUALIZAR_USUARIO = """
    UPDATE usuario SET
        correo = %(correo)s,
        nombre = %(nombre)s,
        hash_contrasena = %(hash_contrasena)s,
        rol = %(rol)s,
        activo = %(activo)s,
        intentos_fallidos = %(intentos_fallidos)s,
        bloqueado_hasta = %(bloqueado_hasta)s,
        hash_codigo = %(hash_codigo)s,
        codigo_vence_en = %(codigo_vence_en)s,
        id_empleado = %(id_empleado)s
    WHERE id_usuario = %(id_usuario)s
"""

BORRAR_USUARIO = """
    DELETE FROM usuario WHERE id_usuario = %(id_usuario)s
"""

LISTAR_USUARIO = """
    SELECT * FROM usuario ORDER BY id_usuario
"""

# usuario con los datos de su empleado (JOIN por la llave foranea)
LISTAR_USUARIO_CON_EMPLEADO_POR_ID_EMPLEADO = """
    SELECT t.*, d.*
    FROM usuario t
    LEFT JOIN empleado d ON d.id_empleado = t.id_empleado
"""

# ============================================================================
# periodo
# ============================================================================

@dataclass
class Periodo:
    id_periodo: int
    anio: int
    numero: int
    fecha_inicio: date
    fecha_fin: date
    fecha_pago: date
    estado: str
    autorizado_en: datetime | None = None
    motivo_rechazo: str | None = None
    id_usuario: int | None = None

INSERTAR_PERIODO = """
    INSERT INTO periodo (anio, numero, fecha_inicio, fecha_fin, fecha_pago, estado, autorizado_en, motivo_rechazo, id_usuario)
    VALUES (%(anio)s, %(numero)s, %(fecha_inicio)s, %(fecha_fin)s, %(fecha_pago)s, %(estado)s, %(autorizado_en)s, %(motivo_rechazo)s, %(id_usuario)s)
    RETURNING id_periodo
"""

BUSCAR_PERIODO = """
    SELECT * FROM periodo WHERE id_periodo = %(id_periodo)s
"""

ACTUALIZAR_PERIODO = """
    UPDATE periodo SET
        anio = %(anio)s,
        numero = %(numero)s,
        fecha_inicio = %(fecha_inicio)s,
        fecha_fin = %(fecha_fin)s,
        fecha_pago = %(fecha_pago)s,
        estado = %(estado)s,
        autorizado_en = %(autorizado_en)s,
        motivo_rechazo = %(motivo_rechazo)s,
        id_usuario = %(id_usuario)s
    WHERE id_periodo = %(id_periodo)s
"""

BORRAR_PERIODO = """
    DELETE FROM periodo WHERE id_periodo = %(id_periodo)s
"""

LISTAR_PERIODO = """
    SELECT * FROM periodo ORDER BY id_periodo
"""

# periodo con los datos de su usuario (JOIN por la llave foranea)
LISTAR_PERIODO_CON_USUARIO_POR_ID_USUARIO = """
    SELECT t.*, d.*
    FROM periodo t
    LEFT JOIN usuario d ON d.id_usuario = t.id_usuario
"""

# ============================================================================
# incidencia
# ============================================================================

@dataclass
class Incidencia:
    id_incidencia: int
    tipo: str
    cantidad: Decimal
    estado: str
    capturada_en: datetime
    id_usuario_captura: int
    id_empleado: int
    id_periodo: int
    comentario: str | None = None
    id_usuario_revisa: int | None = None

INSERTAR_INCIDENCIA = """
    INSERT INTO incidencia (tipo, cantidad, estado, comentario, capturada_en, id_usuario_captura, id_usuario_revisa, id_empleado, id_periodo)
    VALUES (%(tipo)s, %(cantidad)s, %(estado)s, %(comentario)s, %(capturada_en)s, %(id_usuario_captura)s, %(id_usuario_revisa)s, %(id_empleado)s, %(id_periodo)s)
    RETURNING id_incidencia
"""

BUSCAR_INCIDENCIA = """
    SELECT * FROM incidencia WHERE id_incidencia = %(id_incidencia)s
"""

ACTUALIZAR_INCIDENCIA = """
    UPDATE incidencia SET
        tipo = %(tipo)s,
        cantidad = %(cantidad)s,
        estado = %(estado)s,
        comentario = %(comentario)s,
        capturada_en = %(capturada_en)s,
        id_usuario_captura = %(id_usuario_captura)s,
        id_usuario_revisa = %(id_usuario_revisa)s,
        id_empleado = %(id_empleado)s,
        id_periodo = %(id_periodo)s
    WHERE id_incidencia = %(id_incidencia)s
"""

BORRAR_INCIDENCIA = """
    DELETE FROM incidencia WHERE id_incidencia = %(id_incidencia)s
"""

LISTAR_INCIDENCIA = """
    SELECT * FROM incidencia ORDER BY id_incidencia
"""

# incidencia con los datos de su usuario (JOIN por la llave foranea)
LISTAR_INCIDENCIA_CON_USUARIO_POR_ID_USUARIO_CAPTURA = """
    SELECT t.*, d.*
    FROM incidencia t
    JOIN usuario d ON d.id_usuario = t.id_usuario_captura
"""

# incidencia con los datos de su usuario (JOIN por la llave foranea)
LISTAR_INCIDENCIA_CON_USUARIO_POR_ID_USUARIO_REVISA = """
    SELECT t.*, d.*
    FROM incidencia t
    LEFT JOIN usuario d ON d.id_usuario = t.id_usuario_revisa
"""

# incidencia con los datos de su empleado (JOIN por la llave foranea)
LISTAR_INCIDENCIA_CON_EMPLEADO_POR_ID_EMPLEADO = """
    SELECT t.*, d.*
    FROM incidencia t
    JOIN empleado d ON d.id_empleado = t.id_empleado
"""

# incidencia con los datos de su periodo (JOIN por la llave foranea)
LISTAR_INCIDENCIA_CON_PERIODO_POR_ID_PERIODO = """
    SELECT t.*, d.*
    FROM incidencia t
    JOIN periodo d ON d.id_periodo = t.id_periodo
"""

# ============================================================================
# recibo
# ============================================================================

@dataclass
class Recibo:
    id_recibo: int
    dias_pagados: Decimal
    salario_diario: Decimal
    sbc: Decimal
    total_percepciones: Decimal
    total_deducciones: Decimal
    neto: Decimal
    id_empleado: int
    id_periodo: int
    uuid_timbre: str | None = None
    timbrado_en: datetime | None = None

INSERTAR_RECIBO = """
    INSERT INTO recibo (dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto, uuid_timbre, timbrado_en, id_empleado, id_periodo)
    VALUES (%(dias_pagados)s, %(salario_diario)s, %(sbc)s, %(total_percepciones)s, %(total_deducciones)s, %(neto)s, %(uuid_timbre)s, %(timbrado_en)s, %(id_empleado)s, %(id_periodo)s)
    RETURNING id_recibo
"""

BUSCAR_RECIBO = """
    SELECT * FROM recibo WHERE id_recibo = %(id_recibo)s
"""

ACTUALIZAR_RECIBO = """
    UPDATE recibo SET
        dias_pagados = %(dias_pagados)s,
        salario_diario = %(salario_diario)s,
        sbc = %(sbc)s,
        total_percepciones = %(total_percepciones)s,
        total_deducciones = %(total_deducciones)s,
        neto = %(neto)s,
        uuid_timbre = %(uuid_timbre)s,
        timbrado_en = %(timbrado_en)s,
        id_empleado = %(id_empleado)s,
        id_periodo = %(id_periodo)s
    WHERE id_recibo = %(id_recibo)s
"""

BORRAR_RECIBO = """
    DELETE FROM recibo WHERE id_recibo = %(id_recibo)s
"""

LISTAR_RECIBO = """
    SELECT * FROM recibo ORDER BY id_recibo
"""

# recibo con los datos de su empleado (JOIN por la llave foranea)
LISTAR_RECIBO_CON_EMPLEADO_POR_ID_EMPLEADO = """
    SELECT t.*, d.*
    FROM recibo t
    JOIN empleado d ON d.id_empleado = t.id_empleado
"""

# recibo con los datos de su periodo (JOIN por la llave foranea)
LISTAR_RECIBO_CON_PERIODO_POR_ID_PERIODO = """
    SELECT t.*, d.*
    FROM recibo t
    JOIN periodo d ON d.id_periodo = t.id_periodo
"""

# ============================================================================
# descuento
# ============================================================================

@dataclass
class Descuento:
    id_descuento: int
    tipo: str
    monto_semanal: Decimal
    fecha_inicio: date
    activo: bool
    id_empleado: int
    monto_total: Decimal | None = None

INSERTAR_DESCUENTO = """
    INSERT INTO descuento (tipo, monto_semanal, monto_total, fecha_inicio, activo, id_empleado)
    VALUES (%(tipo)s, %(monto_semanal)s, %(monto_total)s, %(fecha_inicio)s, %(activo)s, %(id_empleado)s)
    RETURNING id_descuento
"""

BUSCAR_DESCUENTO = """
    SELECT * FROM descuento WHERE id_descuento = %(id_descuento)s
"""

ACTUALIZAR_DESCUENTO = """
    UPDATE descuento SET
        tipo = %(tipo)s,
        monto_semanal = %(monto_semanal)s,
        monto_total = %(monto_total)s,
        fecha_inicio = %(fecha_inicio)s,
        activo = %(activo)s,
        id_empleado = %(id_empleado)s
    WHERE id_descuento = %(id_descuento)s
"""

BORRAR_DESCUENTO = """
    DELETE FROM descuento WHERE id_descuento = %(id_descuento)s
"""

LISTAR_DESCUENTO = """
    SELECT * FROM descuento ORDER BY id_descuento
"""

# descuento con los datos de su empleado (JOIN por la llave foranea)
LISTAR_DESCUENTO_CON_EMPLEADO_POR_ID_EMPLEADO = """
    SELECT t.*, d.*
    FROM descuento t
    JOIN empleado d ON d.id_empleado = t.id_empleado
"""

# ============================================================================
# concepto
# ============================================================================

@dataclass
class Concepto:
    clave: str
    nombre: str
    tipo: str
    clave_sat: str

INSERTAR_CONCEPTO = """
    INSERT INTO concepto (clave, nombre, tipo, clave_sat)
    VALUES (%(clave)s, %(nombre)s, %(tipo)s, %(clave_sat)s)
    RETURNING clave
"""

BUSCAR_CONCEPTO = """
    SELECT * FROM concepto WHERE clave = %(clave)s
"""

ACTUALIZAR_CONCEPTO = """
    UPDATE concepto SET
        nombre = %(nombre)s,
        tipo = %(tipo)s,
        clave_sat = %(clave_sat)s
    WHERE clave = %(clave)s
"""

BORRAR_CONCEPTO = """
    DELETE FROM concepto WHERE clave = %(clave)s
"""

LISTAR_CONCEPTO = """
    SELECT * FROM concepto ORDER BY clave
"""

# ============================================================================
# desglose
# ============================================================================

@dataclass
class Desglose:
    id_recibo: int
    clave_concepto: str
    importe: Decimal
    importe_exento: Decimal
    detalle: str
    id_descuento: int | None = None

INSERTAR_DESGLOSE = """
    INSERT INTO desglose (id_recibo, clave_concepto, importe, importe_exento, detalle, id_descuento)
    VALUES (%(id_recibo)s, %(clave_concepto)s, %(importe)s, %(importe_exento)s, %(detalle)s, %(id_descuento)s)
    RETURNING id_recibo, clave_concepto
"""

BUSCAR_DESGLOSE = """
    SELECT * FROM desglose WHERE id_recibo = %(id_recibo)s AND clave_concepto = %(clave_concepto)s
"""

ACTUALIZAR_DESGLOSE = """
    UPDATE desglose SET
        importe = %(importe)s,
        importe_exento = %(importe_exento)s,
        detalle = %(detalle)s,
        id_descuento = %(id_descuento)s
    WHERE id_recibo = %(id_recibo)s AND clave_concepto = %(clave_concepto)s
"""

BORRAR_DESGLOSE = """
    DELETE FROM desglose WHERE id_recibo = %(id_recibo)s AND clave_concepto = %(clave_concepto)s
"""

LISTAR_DESGLOSE = """
    SELECT * FROM desglose ORDER BY id_recibo, clave_concepto
"""

# desglose con los datos de su descuento (JOIN por la llave foranea)
LISTAR_DESGLOSE_CON_DESCUENTO_POR_ID_DESCUENTO = """
    SELECT t.*, d.*
    FROM desglose t
    LEFT JOIN descuento d ON d.id_descuento = t.id_descuento
"""

# desglose con los datos de su concepto (JOIN por la llave foranea)
LISTAR_DESGLOSE_CON_CONCEPTO_POR_CLAVE_CONCEPTO = """
    SELECT t.*, d.*
    FROM desglose t
    JOIN concepto d ON d.clave = t.clave_concepto
"""

# desglose con los datos de su recibo (JOIN por la llave foranea)
LISTAR_DESGLOSE_CON_RECIBO_POR_ID_RECIBO = """
    SELECT t.*, d.*
    FROM desglose t
    JOIN recibo d ON d.id_recibo = t.id_recibo
"""

# ============================================================================
# bitacora
# ============================================================================

@dataclass
class Bitacora:
    id_bitacora: int
    tabla: str
    id_registro: str
    accion: str
    usuario_bd: str
    fecha: datetime
    antes: dict | None = None
    despues: dict | None = None
    id_usuario_app: int | None = None

INSERTAR_BITACORA = """
    INSERT INTO bitacora (id_bitacora, tabla, id_registro, accion, antes, despues, id_usuario_app, usuario_bd, fecha)
    VALUES (%(id_bitacora)s, %(tabla)s, %(id_registro)s, %(accion)s, %(antes)s, %(despues)s, %(id_usuario_app)s, %(usuario_bd)s, %(fecha)s)
    RETURNING id_bitacora
"""

BUSCAR_BITACORA = """
    SELECT * FROM bitacora WHERE id_bitacora = %(id_bitacora)s
"""

ACTUALIZAR_BITACORA = """
    UPDATE bitacora SET
        tabla = %(tabla)s,
        id_registro = %(id_registro)s,
        accion = %(accion)s,
        antes = %(antes)s,
        despues = %(despues)s,
        id_usuario_app = %(id_usuario_app)s,
        usuario_bd = %(usuario_bd)s,
        fecha = %(fecha)s
    WHERE id_bitacora = %(id_bitacora)s
"""

BORRAR_BITACORA = """
    DELETE FROM bitacora WHERE id_bitacora = %(id_bitacora)s
"""

LISTAR_BITACORA = """
    SELECT * FROM bitacora ORDER BY id_bitacora
"""

