"""
Genera el MODELO CONCEPTUAL (Entidad-Relación) de Raya 2.0 como archivo de brModelo:
    case/raya_conceptual.xml

    python case/generar_conceptual.py

Por qué un script y no dibujarlo a mano: el modelo queda como texto, se revisa en git y se
regenera igual cada vez. Después, en brModelo (edición CASE):
    Archivo > Abrir > raya_conceptual.xml
    Diagrama > Comandos > Convertir a lógico automáticamente   (modelo relacional)
    Diagrama > Comandos > Generar código > Script SQL (DDL) para… > PostgreSQL

Notación de Heuser (la de brModelo): el par (mín,máx) junto a una entidad E dice con
cuántas ocurrencias de E se asocia UNA ocurrencia de la otra entidad.
    AREA (1,1) —agrupa— (0,n) EMPLEADO
    = cada empleado está en exactamente 1 área; un área agrupa de 0 a n empleados.

Lo que este modelo NO tiene, a propósito, porque es conceptual: llaves foráneas. Las pone
la conversión al modelo lógico.
"""
import random
from pathlib import Path
from xml.sax.saxutils import escape

SALIDA = Path(__file__).resolve().parent / "raya_conceptual.xml"

# Códigos de cardinalidad de brModelo (enum TiposCard: C11, C01, C1N, C0N)
CARD = {"(1,1)": 0, "(0,1)": 1, "(1,n)": 2, "(0,n)": 3}

ENT_W, ENT_H = 150, 50
REL_W, REL_H = 110, 60
PASO_ATR = 20
DY = 260        # todo baja 260 px para que los atributos que van arriba quepan en la hoja

_ids = iter(range(2, 10_000))   # el 1 es el propio DIAGRAMA
elementos = []


def _base(texto, bounds, dicc="", obs=""):
    x, y, w, h = bounds
    y += DY
    return (
        f'<Bounds Height="{h}" Left="{x}" Top="{y}" Width="{w}"/>'
        f"<Texto>{escape(texto)}</Texto>"
        f"<Observacao>{escape(obs)}</Observacao>"
        f"<Dicionario>{escape(dicc)}</Dicionario>"
        '<Fonte Estilo="1" Nome="Arial" Tamanho="12"/>'
        '<Ancorado Valor="false"/>'
    )


def _ligacao(id_a, id_b, puntos, card="", papel=""):
    """Línea entre dos figuras. Si trae cardinalidad, se dibuja junto a la punta A."""
    pts = "".join(f'<Ponto Left="{px}" Top="{py + DY}"/>' for px, py in puntos)
    card_xml = ""
    if card:
        (ax, ay), (bx, by) = puntos[0], puntos[1]
        cx = ax + (12 if bx > ax else -48 if bx < ax else 6)
        cy = ay + (6 if by > ay else -22 if by < ay else -20)
        card_xml = (
            f'<Cardinalidade ID="{next(_ids)}">'
            + _base(f"Cardinalidade_{id_a}", (cx, cy, 38, 15))
            + '<TamanhoAutmatico Valor="true"/>'
            f'<Card Valor="{CARD[card]}"/>'
            '<MovimentacaoManual Valor="false"/>'
            f'<Papel Valor="{escape(papel)}"/>'
            "</Cardinalidade>"
        )
    elementos.append(
        f'<Ligacao ID="{next(_ids)}">'
        '<Tag LinhaMestre="-1"/><Dashed Valor="false"/><Ancorado Valor="false"/>'
        '<TemSetaPontaA Valor="false"/><TemSetaPontaB Valor="false"/>'
        '<SetaAberta Valor="true"/><SetaLargura Valor="10"/>'
        '<Inteligente Valor="false"/><Largura Valor="1"/>'
        f'<Ligacoes PontaA="{id_a}" PontaB="{id_b}"/>'
        f"<Pontos>{pts}</Pontos>{card_xml}</Ligacao>"
    )


def entidad(nombre, x, y, dicc, ancho=ENT_W):
    id_ = next(_ids)
    elementos.append(
        f'<Entidade ID="{id_}">' + _base(nombre, (x, y, ancho, ENT_H), dicc)
        + '<AtributosOcultos Valor=""/></Entidade>'
    )
    return {"id": id_, "x": x, "y": y, "w": ancho, "h": ENT_H}


def relacion(nombre, x, y, dicc):
    id_ = next(_ids)
    ancho = max(REL_W, 9 * len(nombre) + 16)
    elementos.append(
        f'<Relacionamento ID="{id_}">' + _base(nombre, (x, y, ancho, REL_H), dicc)
        + "</Relacionamento>"
    )
    return {"id": id_, "x": x, "y": y, "w": ancho, "h": REL_H}


def entidad_asociativa(nombre, relacion_interna, x, y, w, h, dicc):
    """
    Entidad asociativa (Heuser): una relación N:M a la que se trata como entidad para poder
    relacionarla con otra cosa. Se dibuja como un rombo dentro de un rectángulo.
    Las líneas de las entidades que asocia van al ROMBO (id_interno); las relaciones de la
    entidad asociativa con otras entidades van al RECTÁNGULO (id).
    """
    id_ = next(_ids)
    id_int = next(_ids)
    elementos.append(
        f'<EntidadeAssociativa ID="{id_}">' + _base(nombre, (x, y, w, h), dicc)
        + '<AtributosOcultos Valor=""/>'
        f'<Relacionamento ID="{id_int}">' + _base(relacion_interna, (x + 20, y + 15, w - 40, h - 25), dicc)
        + "</Relacionamento></EntidadeAssociativa>"
    )
    return ({"id": id_, "x": x, "y": y, "w": w, "h": h},
            {"id": id_int, "x": x + 20, "y": y + 15, "w": w - 40, "h": h - 25})


def atributos(dueno, lista, lado):
    """
    Dibuja los atributos como un "peine".
      lista: tuplas (nombre, tipo). "*nombre" = IDENTIFICADOR; "?nombre" = OPCIONAL (0,1).
      lado:  "izq" / "der" = columna bajo el dueño, pegada a ese borde;
             "arriba"      = columna sobre el dueño, borde izquierdo.
    """
    x, y, w, h = dueno["x"], dueno["y"], dueno["w"], dueno["h"]
    espina = x + 12 if lado in ("izq", "arriba") else x + w - 12
    for i, (nombre, tipo) in enumerate(lista):
        ident = nombre.startswith("*")
        opcional = nombre.startswith("?")
        nombre = nombre.lstrip("*?")
        if lado == "arriba":
            top = y - 22 - (len(lista) - 1 - i) * PASO_ATR
            fin = (espina, y)
        else:
            top = y + h + 12 + i * PASO_ATR
            fin = (espina, y + h)
        left = espina + 12
        id_ = next(_ids)
        elementos.append(
            f'<Atributo ID="{id_}">'
            + _base(nombre, (left, top, 8 * len(nombre) + 16, 14))
            + '<DirecaoFromInspector Valor="0"/><Autosize Valor="true"/>'
            f'<Identificador Valor="{str(ident).lower()}"/>'
            f'<Opcional Valor="{str(opcional).lower()}"/><Multivalorado Valor="false"/>'
            f'<CardMinFromString Valor="{0 if opcional else 1}"/><CardMaxFromString Valor="1"/>'
            f'<TipoAtributo Valor="{escape(tipo)}"/></Atributo>'
        )
        _ligacao(id_, dueno["id"], [(left - 3, top + 4), (espina, top + 4), fin])


def une(ent, rel, card, desde, hasta, papel=""):
    """Liga entidad -> relación con su cardinalidad (del lado de la entidad)."""
    _ligacao(ent["id"], rel["id"], [desde, hasta], card, papel)


# =============================================================================
#  EL MODELO DE RAYA 2.0 (11 entidades; los nombres son los de la base `raya`)
#
#  Fila de arriba: quién usa el sistema.   En medio: el trabajador.   Abajo: la nómina.
#
#     AREA ─agrupa─┐            USUARIO ──autoriza── PERIODO
#                  │               │  ╲                 │  │
#     PUESTO ─ocupa┤        accede como  captura/revisa  │ incluye
#                  │               │       ╲         registra │
#                  EMPLEADO ─presenta───── INCIDENCIA ─┘      │
#                  │   │  ╰─────────────cobra────────────── RECIBO
#               tiene  es jefe de                              │
#                  │                                     [DESGLOSE] ── CONCEPTO
#               DESCUENTO ───────aplica────────────────────┘
#
#  BITACORA no se relaciona con nadie: la llenan los triggers.
# =============================================================================

usuario  = entidad("USUARIO",    900, 120,  "Persona que entra al sistema con correo y contraseña; tiene un rol", 220)
autoriza = relacion("autoriza", 1240, 115,  "Dirección autoriza la semana antes de pagarla")
periodo  = entidad("PERIODO",   1560, 120,  "Una semana de nómina con su estado: abierto, calculado, autorizado o pagado")

area     = entidad("AREA",       120, 420,  "Departamento de la panadería (producción, mostrador, reparto...)")
agrupa   = relacion("agrupa",    380, 415,  "Cada empleado pertenece a un área")
accede   = relacion("accede como", 920, 290, "Un empleado puede tener usuario para ver sus recibos")
captura  = relacion("captura",  1120, 290,  "El supervisor captura la incidencia")
revisa   = relacion("revisa",   1300, 290,  "RH aprueba o rechaza la incidencia (no puede ser quien la capturó)")

empleado = entidad("EMPLEADO",   650, 520,  "Trabajador de la panadería; nunca se borra, se da de baja", 260)
presenta = relacion("presenta", 1010, 515,  "Lo que le pasó a un trabajador en la semana")
incidenc = entidad("INCIDENCIA", 1230, 520, "Falta, incapacidad u horas extra de una semana; una por tipo")
registra = relacion("registra", 1420, 400,  "La incidencia es de una semana")

puesto   = entidad("PUESTO",     120, 640,  "Puesto con su tabulador (salario mínimo y máximo)")
ocupa    = relacion("ocupa",     380, 635,  "Cada empleado ocupa un puesto")

jefe     = relacion("es jefe de", 560, 850, "Relación recursiva: un empleado puede ser jefe de otros")
tiene    = relacion("tiene",     805, 850,  "Descuentos fijos que se cobran cada semana")
cobra    = relacion("cobra",    1080, 850,  "Un empleado cobra un recibo por semana")
incluye  = relacion("incluye",  1580, 640,  "La semana tiene un recibo por empleado")
recibo   = entidad("RECIBO",    1560, 850,  "Lo que se paga a un empleado en una semana: totales y timbre")

descuent = entidad("DESCUENTO",  785, 1150, "INFONAVIT, FONACOT o préstamo: cuánto por semana y, si aplica, el total")
aplica   = relacion("aplica",   1000, 1145, "El renglón del recibo cobra un descuento")
desglose, desglosa = entidad_asociativa("DESGLOSE", "desglosa", 1300, 1110, 200, 110,
                                        "Cada renglón del recibo: un concepto con su importe y su cuenta")
concepto = entidad("CONCEPTO",  1720, 1140, "Catálogo de percepciones y deducciones con su clave del SAT")

bitacora = entidad("BITACORA",   120, 1150, "Quién cambió qué y cuándo; la llenan triggers, nadie la edita")

atributos(usuario, [("*id_usuario", "INTEGER"), ("correo", "VARCHAR(120)"), ("nombre", "VARCHAR(120)"),
                    ("hash_contrasena", "VARCHAR(255)"), ("rol", "VARCHAR(10)"), ("activo", "BOOLEAN"),
                    ("intentos_fallidos", "SMALLINT"), ("?bloqueado_hasta", "TIMESTAMP"),
                    ("?hash_codigo", "VARCHAR(255)"), ("?codigo_vence_en", "TIMESTAMP")], "arriba")
atributos(periodo, [("*id_periodo", "INTEGER"), ("anio", "SMALLINT"), ("numero", "SMALLINT"),
                    ("fecha_inicio", "DATE"), ("fecha_fin", "DATE"), ("fecha_pago", "DATE"),
                    ("estado", "VARCHAR(10)"), ("?autorizado_en", "TIMESTAMP"),
                    ("?motivo_rechazo", "VARCHAR(300)")], "arriba")
atributos(area, [("*id_area", "INTEGER"), ("nombre", "VARCHAR(60)")], "arriba")
atributos(puesto, [("*id_puesto", "INTEGER"), ("nombre", "VARCHAR(60)"), ("salario_minimo", "NUMERIC(10,2)"),
                   ("salario_maximo", "NUMERIC(10,2)")], "izq")
atributos(empleado, [("*id_empleado", "INTEGER"), ("numero_empleado", "VARCHAR(6)"), ("nombre", "VARCHAR(60)"),
                     ("apellidos", "VARCHAR(80)"), ("rfc", "CHAR(13)"), ("curp", "CHAR(18)"), ("nss", "CHAR(11)"),
                     ("correo", "VARCHAR(120)"), ("fecha_ingreso", "DATE"), ("salario_diario", "NUMERIC(10,2)"),
                     ("sindicalizado", "BOOLEAN"), ("forma_pago", "VARCHAR(13)"), ("?clabe", "CHAR(18)"),
                     ("estatus", "VARCHAR(6)"), ("?fecha_baja", "DATE")], "arriba")
atributos(incidenc, [("*id_incidencia", "INTEGER"), ("tipo", "VARCHAR(11)"), ("cantidad", "NUMERIC(5,2)"),
                     ("estado", "VARCHAR(9)"), ("?comentario", "VARCHAR(300)"), ("capturada_en", "TIMESTAMP")], "der")
atributos(recibo, [("*id_recibo", "INTEGER"), ("dias_pagados", "NUMERIC(7,4)"), ("salario_diario", "NUMERIC(10,2)"),
                   ("sbc", "NUMERIC(10,2)"), ("total_percepciones", "NUMERIC(12,2)"),
                   ("total_deducciones", "NUMERIC(12,2)"), ("neto", "NUMERIC(12,2)"),
                   ("?uuid_timbre", "UUID"), ("?timbrado_en", "TIMESTAMP")], "der")
atributos(descuent, [("*id_descuento", "INTEGER"), ("tipo", "VARCHAR(9)"), ("monto_semanal", "NUMERIC(10,2)"),
                     ("?monto_total", "NUMERIC(12,2)"), ("fecha_inicio", "DATE"), ("activo", "BOOLEAN")], "izq")
# Atributos de la entidad asociativa: no son del recibo ni del concepto, son de "este concepto en este recibo"
atributos(desglose, [("importe", "NUMERIC(12,2)"), ("importe_exento", "NUMERIC(12,2)"), ("detalle", "TEXT")], "izq")
atributos(concepto, [("*clave", "VARCHAR(20)"), ("nombre", "VARCHAR(60)"), ("tipo", "VARCHAR(10)"),
                     ("clave_sat", "CHAR(3)")], "der")
atributos(bitacora, [("*id_bitacora", "BIGINT"), ("tabla", "VARCHAR(40)"), ("id_registro", "VARCHAR(40)"),
                     ("accion", "VARCHAR(6)"), ("?antes", "JSONB"), ("?despues", "JSONB"),
                     ("?id_usuario_app", "INTEGER"), ("usuario_bd", "VARCHAR(63)"), ("fecha", "TIMESTAMP")], "der")

# --- Relaciones y cardinalidades (el par va junto a la entidad) -----------------------
une(usuario,  autoriza, "(0,1)", (1120, 145), (1240, 145))
une(periodo,  autoriza, "(0,n)", (1560, 145), (1350, 145))

une(area,     agrupa,   "(1,1)", (270, 445), (380, 445))
une(empleado, agrupa,   "(0,n)", (650, 530), (490, 445))
une(puesto,   ocupa,    "(1,1)", (270, 665), (380, 665))
une(empleado, ocupa,    "(0,n)", (650, 560), (490, 665))

une(empleado, accede,   "(0,1)", (910, 530), (975, 350))   # primero EMPLEADO: la llave va a USUARIO
une(usuario,  accede,   "(0,1)", (930, 170), (975, 290))
une(usuario,  captura,  "(1,1)", (1000, 170), (1175, 290))
une(incidenc, captura,  "(0,n)", (1250, 520), (1175, 350))
une(usuario,  revisa,   "(0,1)", (1080, 170), (1355, 290))
une(incidenc, revisa,   "(0,n)", (1330, 520), (1355, 350))

une(empleado, presenta, "(1,1)", (910, 550), (1010, 545))
une(incidenc, presenta, "(0,n)", (1230, 545), (1120, 545))
une(periodo,  registra, "(1,1)", (1575, 170), (1475, 400))
une(incidenc, registra, "(0,n)", (1370, 520), (1475, 460))

une(empleado, jefe,     "(0,1)", (660, 570), (585, 850), "jefe")
une(empleado, jefe,     "(0,n)", (745, 570), (640, 850), "subordinado")
une(empleado, tiene,    "(1,1)", (860, 570), (860, 850))
une(descuent, tiene,    "(0,n)", (860, 1150), (860, 910))
une(empleado, cobra,    "(1,1)", (910, 565), (1080, 880))
une(recibo,   cobra,    "(0,n)", (1560, 880), (1190, 880))
une(periodo,  incluye,  "(1,1)", (1690, 170), (1635, 640))
une(recibo,   incluye,  "(0,n)", (1635, 850), (1635, 700))

une(recibo,   desglosa, "(0,n)", (1600, 900), (1420, 1125))
une(concepto, desglosa, "(1,n)", (1720, 1165), (1480, 1165))
une(descuent, aplica,   "(0,1)", (935, 1175), (1000, 1175))
une(desglose, aplica,   "(0,n)", (1300, 1175), (1110, 1175))

uid = "-".join(f"{random.getrandbits(16):04X}" for _ in range(4))
xml = ('<?xml version="1.0" encoding="UTF-8" standalone="no"?>'
       f'<DIAGRAMA ID="1" TIPO="tpConceitual" UniversalUnicID="{uid}">' + "".join(elementos) + "</DIAGRAMA>")
SALIDA.write_text(xml, encoding="utf-8")
print(f"{SALIDA.name}: {len(elementos)} figuras")
