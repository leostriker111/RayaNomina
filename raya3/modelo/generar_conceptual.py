"""
Genera el MODELO CONCEPTUAL (Entidad-Relación) de Raya 3.0 como archivo de brModelo:
    raya3/modelo/raya3_conceptual.xml

    python raya3/modelo/generar_conceptual.py

Después, en brModelo (edición CASE):
    Archivo > Abrir > raya3_conceptual.xml
    Diagrama > Comandos > Convertir a lógico automáticamente
    Diagrama > Comandos > Generar código > Script SQL (DDL) para… > PostgreSQL
o todo de un jalón con  .\\raya3\\modelo\\regenerar.ps1

Lo nuevo de la 3.0, y cómo se le "pica" a brModelo para cada cosa
-----------------------------------------------------------------
ATRIBUTO COMPUESTO (nombre, domicilio)
    Es un atributo del que cuelgan otros atributos. En brModelo: se dibuja el atributo
    "nombre" pegado a la entidad y a ÉL (no a la entidad) se le pegan "nombres",
    "primer_apellido" y "segundo_apellido". El inspector lo marca solo como "Compuesto: Sí".
    Al convertir a lógico, brModelo pregunta si lo pasa a otra tabla o a columnas de la
    misma; se elige COLUMNAS: el compuesto desaparece y quedan sus partes.
    La FECHA no se descompone: el tipo DATE ya trae día, mes y año, valida que el 31 de
    febrero no exista, y EXTRACT(year FROM fecha) saca la parte que se necesite.

ENTIDAD DÉBIL (incidencia, ocupacion)
    No tiene identificador propio: se identifica por su DUEÑO más una llave parcial.
    En brModelo: la línea entre la relación y la entidad débil se marca en el inspector
    como "Entidad débil" (se dibuja doble). La llave parcial son sus atributos marcados
    como identificador (fecha y tipo en la incidencia). Nuestra edición CASE, al convertir,
    mete la llave del dueño en la llave primaria: incidencia (id_empleado, fecha, tipo).

VERBOS EN LOS DOS SENTIDOS
    Cada rombo dice "verbo de ida / verbo de regreso", leído de la entidad de la izquierda
    (o de arriba) hacia la otra: AREA "agrupa / pertenece a" PUESTO.

DOS BLOQUES
    A la izquierda, SEGURIDAD (rol, permiso, usuario, bitácora); a la derecha, NÓMINA.
    El único puente es USUARIO "accede como" EMPLEADO.

Notación de Heuser (la de brModelo): el par (mín,máx) junto a una entidad E dice con cuántas
ocurrencias de E se asocia UNA ocurrencia de la otra entidad.
    AREA (1,1) —agrupa / pertenece a— (0,n) PUESTO
    = cada puesto pertenece a exactamente 1 área; un área agrupa de 0 a n puestos.
"""
import random
from pathlib import Path
from xml.sax.saxutils import escape

SALIDA = Path(__file__).resolve().parent / "raya3_conceptual.xml"

# Códigos de cardinalidad de brModelo (enum TiposCard: C11, C01, C1N, C0N)
CARD = {"(1,1)": 0, "(0,1)": 1, "(1,n)": 2, "(0,n)": 3}

ENT_W, ENT_H = 160, 50
REL_H = 60
PASO = 20       # alto de cada renglón de atributos
DY = 40         # margen de arriba

_ids = iter(range(2, 100_000))   # el 1 es el propio DIAGRAMA
elementos = []


def _base(texto, bounds, dicc=""):
    x, y, w, h = bounds
    return (
        f'<Bounds Height="{h}" Left="{x}" Top="{y + DY}" Width="{w}"/>'
        f"<Texto>{escape(texto)}</Texto><Observacao></Observacao>"
        f"<Dicionario>{escape(dicc)}</Dicionario>"
        '<Fonte Estilo="1" Nome="Arial" Tamanho="12"/><Ancorado Valor="false"/>'
    )


def _ligacao(id_a, id_b, puntos, card="", papel="", debil=False):
    """Línea entre dos figuras. Con cardinalidad, el par se dibuja junto a la punta A.
    debil=True: línea doble (Largura 2) = "Entidad débil" en el inspector de brModelo."""
    pts = "".join(f'<Ponto Left="{px}" Top="{py + DY}"/>' for px, py in puntos)
    card_xml = ""
    if card:
        (ax, ay), (bx, by) = puntos[0], puntos[1]
        cx = ax + (12 if bx > ax else -48 if bx < ax else 6)
        cy = ay + (6 if by > ay else -22 if by < ay else -20)
        card_xml = (
            f'<Cardinalidade ID="{next(_ids)}">' + _base(f"Cardinalidade_{id_a}", (cx, cy, 38, 15))
            + f'<TamanhoAutmatico Valor="true"/><Card Valor="{CARD[card]}"/>'
            f'<MovimentacaoManual Valor="false"/><Papel Valor="{escape(papel)}"/></Cardinalidade>'
        )
    elementos.append(
        f'<Ligacao ID="{next(_ids)}"><Tag LinhaMestre="-1"/><Dashed Valor="false"/><Ancorado Valor="false"/>'
        '<TemSetaPontaA Valor="false"/><TemSetaPontaB Valor="false"/><SetaAberta Valor="true"/>'
        f'<SetaLargura Valor="10"/><Inteligente Valor="false"/><Largura Valor="{2 if debil else 1}"/>'
        f'<Ligacoes PontaA="{id_a}" PontaB="{id_b}"/><Pontos>{pts}</Pontos>{card_xml}</Ligacao>'
    )


def entidad(nombre, x, y, dicc, ancho=ENT_W):
    id_ = next(_ids)
    elementos.append(f'<Entidade ID="{id_}">' + _base(nombre, (x, y, ancho, ENT_H), dicc)
                     + '<AtributosOcultos Valor=""/></Entidade>')
    return {"id": id_, "x": x, "y": y, "w": ancho, "h": ENT_H}


def relacion(nombre, x, y, dicc):
    id_ = next(_ids)
    ancho = max(110, 8 * len(nombre) + 30)
    elementos.append(f'<Relacionamento ID="{id_}">' + _base(nombre, (x, y, ancho, REL_H), dicc) + "</Relacionamento>")
    return {"id": id_, "x": x, "y": y, "w": ancho, "h": REL_H}


def entidad_asociativa(nombre, relacion_interna, x, y, w, h, dicc):
    """
    Entidad asociativa (Heuser): una relación N:M tratada como entidad. Rombo dentro de un
    rectángulo. Las líneas de las entidades que asocia van al ROMBO (segundo valor que regresa).
    Así la tabla sale con el nombre de la entidad (PUESTO_PRESTACION), no con el del verbo.
    """
    id_, id_int = next(_ids), next(_ids)
    elementos.append(
        f'<EntidadeAssociativa ID="{id_}">' + _base(nombre, (x, y, w, h), dicc) + '<AtributosOcultos Valor=""/>'
        f'<Relacionamento ID="{id_int}">' + _base(relacion_interna, (x + 20, y + 15, w - 40, h - 25), dicc)
        + "</Relacionamento></EntidadeAssociativa>")
    return ({"id": id_, "x": x, "y": y, "w": w, "h": h},
            {"id": id_int, "x": x + 20, "y": y + 15, "w": w - 40, "h": h - 25})


def _atributo(nombre, tipo, left, top, ident=False, opcional=False):
    id_ = next(_ids)
    ancho = 8 * len(nombre) + 16
    elementos.append(
        f'<Atributo ID="{id_}">' + _base(nombre, (left, top, ancho, 14))
        + '<DirecaoFromInspector Valor="0"/><Autosize Valor="true"/>'
        f'<Identificador Valor="{str(ident).lower()}"/><Opcional Valor="{str(opcional).lower()}"/>'
        f'<Multivalorado Valor="false"/><CardMinFromString Valor="{0 if opcional else 1}"/>'
        f'<CardMaxFromString Valor="1"/><TipoAtributo Valor="{escape(tipo)}"/></Atributo>')
    return id_, ancho


def atributos(dueno, lista, lado):
    """
    Dibuja los atributos como un "peine" pegado a un borde del dueño.
      lista: (nombre, tipo)            atributo simple. "*nombre" = IDENTIFICADOR; "?nombre" = OPCIONAL
             (nombre, [(hijo, tipo)])  atributo COMPUESTO: los hijos se cuelgan a su derecha
      lado:  "abajo" = columna bajo el dueño; "arriba" = columna sobre el dueño (borde izquierdo)
    """
    x, y, w, h = dueno["x"], dueno["y"], dueno["w"], dueno["h"]
    espina = x + 12
    renglones = sum(len(t) if isinstance(t, list) else 1 for _, t in lista)
    r = 0
    for nombre, tipo in lista:
        ident, opcional, nombre = nombre.startswith("*"), nombre.startswith("?"), nombre.lstrip("*?")
        if lado == "arriba":
            top, fin = y - 22 - (renglones - 1 - r) * PASO, (espina, y)
        else:
            top, fin = y + h + 12 + r * PASO, (espina, y + h)
        left = espina + 12
        if isinstance(tipo, list):                      # ---- atributo compuesto
            id_padre, ancho = _atributo(nombre, "", left, top)
            _ligacao(id_padre, dueno["id"], [(left - 3, top + 4), (espina, top + 4), fin])
            borde = left + ancho + 3                    # los hijos se pegan al lado DERECHO del padre
            for k, (hijo, tipo_hijo) in enumerate(tipo):
                opc_h = hijo.startswith("?")
                hijo = hijo.lstrip("?")
                top_h = top + k * PASO if lado != "arriba" else top + k * PASO
                id_h, _ = _atributo(hijo, tipo_hijo, borde + 40, top_h, opcional=opc_h)
                _ligacao(id_h, id_padre, [(borde + 37, top_h + 4), (borde + 18, top_h + 4), (borde + 18, top + 7), (borde, top + 7)])
            r += len(tipo)
        else:                                           # ---- atributo simple
            id_a, _ = _atributo(nombre, tipo, left, top, ident, opcional)
            _ligacao(id_a, dueno["id"], [(left - 3, top + 4), (espina, top + 4), fin])
            r += 1


def une(ent, rel, card, desde, hasta, papel="", debil=False, via=()):
    """Liga entidad -> relación con su cardinalidad (del lado de la entidad)."""
    _ligacao(ent["id"], rel["id"], [desde, *via, hasta], card, papel, debil)


def centro_izq(f):
    return (f["x"], f["y"] + f["h"] // 2)


def centro_der(f):
    return (f["x"] + f["w"], f["y"] + f["h"] // 2)


def arriba(f, dx=None):
    return (f["x"] + (f["w"] // 2 if dx is None else dx), f["y"])


def abajo(f, dx=None):
    return (f["x"] + (f["w"] // 2 if dx is None else dx), f["y"] + f["h"])


# =============================================================================
#  SEGURIDAD (bloque izquierdo)
# =============================================================================
bitacora = entidad("BITACORA", 40, 560, "Quién cambió qué y cuándo; la llenan triggers, nadie la edita")
genera = relacion("genera / fue hecho por", 240, 555, "Cada movimiento de la bitácora lo hizo un usuario (o nadie: directo en la base)")
usuario = entidad("USUARIO", 500, 560, "Quien entra al sistema con correo y contraseña; tiene un rol")
accede = relacion("accede como / es", 700, 555, "Un usuario puede ser también un empleado (el único puente con la nómina)")
asigna = relacion("tiene / se asigna a", 510, 780, "Cada usuario tiene un rol")
rol = entidad("ROL", 500, 960, "Grupo de permisos: DIRECCION, RH, NOMINAS, SUPERVISOR")
rol_permiso, concede = entidad_asociativa("ROL_PERMISO", "concede", 220, 930, 220, 110,
                                          "Qué permisos concede cada rol (N:M)")
permiso = entidad("PERMISO", 20, 1180, "Algo que se puede hacer: EMPLEADOS_EDITAR, NOMINA_GENERAR...")

atributos(bitacora, [("*id_bitacora", "BIGINT"), ("tabla", "VARCHAR(40)"), ("llave", "VARCHAR(60)"),
                     ("accion", "VARCHAR(6)"), ("?antes", "JSONB"), ("?despues", "JSONB"),
                     ("usuario_bd", "VARCHAR(63)"), ("fecha", "TIMESTAMP")], "arriba")
atributos(usuario, [("*id_usuario", "INTEGER"), ("correo", "VARCHAR(120)"), ("nombre", "VARCHAR(120)"),
                    ("hash_contrasena", "VARCHAR(255)"), ("activo", "BOOLEAN")], "arriba")
atributos(rol, [("*id_rol", "INTEGER"), ("nombre", "VARCHAR(30)")], "abajo")
atributos(permiso, [("*clave", "VARCHAR(30)"), ("descripcion", "VARCHAR(120)")], "abajo")

une(usuario, genera, "(0,1)", centro_izq(usuario), (genera["x"] + genera["w"], 585))
une(bitacora, genera, "(0,n)", centro_der(bitacora), (genera["x"], 585))
une(rol, asigna, "(1,1)", arriba(rol), (580, 840))
une(usuario, asigna, "(0,n)", abajo(usuario, 80), (580, 780))
une(rol, concede, "(0,n)", centro_izq(rol), (concede["x"] + concede["w"], 985))
une(permiso, concede, "(0,n)", arriba(permiso), (concede["x"] + concede["w"] // 2, concede["y"] + concede["h"]))

# =============================================================================
#  NÓMINA (bloque derecho)
# =============================================================================
empleado = entidad("EMPLEADO", 1000, 560, "Trabajador de la panadería; nunca se borra, se da de baja", 200)
jefe = relacion("es jefe de / reporta a", 1260, 455, "Relación recursiva: un empleado puede ser jefe de otros")
ha_ocupado = relacion("ha ocupado / es de", 1290, 555, "Historial de puestos del empleado")
ocupacion = entidad("OCUPACION", 1560, 560, "ENTIDAD DÉBIL: qué puesto tuvo un empleado, desde y hasta cuándo")
corresponde = relacion("es ocupado en / corresponde a", 1780, 555, "Cada renglón del historial es de un puesto")
puesto = entidad("PUESTO", 2120, 560, "Puesto de un área con su tabulador")
agrupa = relacion("pertenece a / agrupa", 2330, 555, "Cada puesto pertenece a un área")
area = entidad("AREA", 2580, 560, "Departamento de la panadería (producción, mostrador, reparto...)")
puesto_prest, otorga = entidad_asociativa("PUESTO_PRESTACION", "otorga", 2090, 760, 230, 110,
                                          "Qué prestaciones otorga cada puesto (N:M)")
prestacion = entidad("PRESTACION", 2120, 990, "Lo que la empresa da además del sueldo: vales, premios")
se_paga = relacion("se paga como / clasifica", 2330, 1150, "Cada prestación aparece en el pago con un concepto")
concepto = entidad("CONCEPTO", 2120, 1440, "Catálogo de percepciones y deducciones con su clave del SAT")

presenta = relacion("presenta / depende de", 1020, 790, "Lo que le pasó a un trabajador un día")
incidencia = entidad("INCIDENCIA", 1020, 960, "ENTIDAD DÉBIL: falta, incapacidad u horas extra de un empleado en un día")
tiene = relacion("tiene / se descuenta a", 1290, 790, "Descuentos fijos que se cobran cada semana")
descuento = entidad("DESCUENTO", 1300, 960, "INFONAVIT, FONACOT o préstamo: cuánto por semana y entre qué fechas")
recibe = relacion("recibe / es para", 1580, 790, "Un empleado recibe un pago por semana")
pago = entidad("PAGO", 1580, 960, "Lo que se le paga a un empleado en una semana (antes: recibo)")
incluye = relacion("corresponde a / incluye", 1560, 1250, "Cada pago es de una semana")
periodo = entidad("PERIODO", 1580, 1440, "Una semana de nómina: calculada o pagada")
detalle, detalla = entidad_asociativa("DETALLE_PAGO", "se detalla en", 1820, 1410, 230, 110,
                                      "Cada renglón del pago: un concepto con su importe y su explicación (N:M)")

atributos(empleado, [
    ("*id_empleado", "INTEGER"), ("numero_empleado", "VARCHAR(6)"),
    ("nombre", [("nombres", "VARCHAR(100)"), ("primer_apellido", "VARCHAR(60)"), ("?segundo_apellido", "VARCHAR(60)")]),
    ("fecha_nacimiento", "DATE"), ("rfc", "CHAR(13)"), ("curp", "CHAR(18)"), ("nss", "CHAR(11)"),
    ("correo", "VARCHAR(120)"),
    ("domicilio", [("calle", "VARCHAR(80)"), ("numero_exterior", "VARCHAR(10)"), ("?numero_interior", "VARCHAR(10)"),
                   ("colonia", "VARCHAR(80)"), ("codigo_postal", "CHAR(5)"), ("municipio", "VARCHAR(80)"),
                   ("entidad", "VARCHAR(40)")]),
    ("fecha_ingreso", "DATE"), ("salario_diario", "NUMERIC(10,2)"), ("sindicalizado", "BOOLEAN"),
    ("forma_pago", "VARCHAR(13)"), ("?clabe", "CHAR(18)"), ("estatus", "VARCHAR(6)"), ("?fecha_baja", "DATE")], "arriba")
atributos(ocupacion, [("*fecha_inicio", "DATE"), ("?fecha_fin", "DATE")], "arriba")
atributos(puesto, [("*id_puesto", "INTEGER"), ("nombre", "VARCHAR(60)"), ("salario_minimo", "NUMERIC(10,2)"),
                   ("salario_maximo", "NUMERIC(10,2)")], "arriba")
atributos(area, [("*id_area", "INTEGER"), ("nombre", "VARCHAR(60)")], "arriba")
atributos(prestacion, [("*id_prestacion", "INTEGER"), ("nombre", "VARCHAR(60)"), ("forma_calculo", "VARCHAR(10)"),
                       ("valor", "NUMERIC(10,2)"), ("requiere_asistencia", "BOOLEAN")], "abajo")
atributos(concepto, [("*clave", "VARCHAR(20)"), ("nombre", "VARCHAR(60)"), ("tipo", "VARCHAR(10)"),
                     ("clave_sat", "CHAR(3)")], "abajo")
atributos(incidencia, [("*fecha", "DATE"), ("*tipo", "VARCHAR(11)"), ("cantidad", "NUMERIC(4,2)"),
                       ("?comentario", "VARCHAR(300)")], "abajo")
atributos(descuento, [("*id_descuento", "INTEGER"), ("tipo", "VARCHAR(9)"), ("monto_semanal", "NUMERIC(10,2)"),
                      ("fecha_inicio", "DATE"), ("?fecha_fin", "DATE")], "abajo")
atributos(pago, [("*id_pago", "INTEGER"), ("dias_pagados", "NUMERIC(7,4)"), ("salario_diario", "NUMERIC(10,2)"),
                 ("sbc", "NUMERIC(10,2)"), ("total_percepciones", "NUMERIC(12,2)"),
                 ("total_deducciones", "NUMERIC(12,2)"), ("neto", "NUMERIC(12,2)")], "abajo")
atributos(periodo, [("*id_periodo", "INTEGER"), ("anio", "SMALLINT"), ("numero", "SMALLINT"),
                    ("fecha_inicio", "DATE"), ("fecha_fin", "DATE"), ("fecha_pago", "DATE"),
                    ("estado", "VARCHAR(10)")], "abajo")
# Atributos de la entidad asociativa: son de "este concepto en este pago"
atributos(detalle, [("importe", "NUMERIC(12,2)"), ("importe_exento", "NUMERIC(12,2)"), ("explicacion", "TEXT")], "abajo")

# --- Relaciones y cardinalidades (el par va junto a la entidad) -------------------------
une(empleado, accede, "(0,1)", centro_izq(empleado), (accede["x"] + accede["w"], 585))   # primero EMPLEADO: la FK va a USUARIO
une(usuario, accede, "(0,1)", centro_der(usuario), (accede["x"], 585))

une(empleado, jefe, "(0,1)", arriba(empleado, 160), (jefe["x"], jefe["y"] + 30), "jefe", via=[(1160, jefe["y"] + 30)])
une(empleado, jefe, "(0,n)", arriba(empleado, 195), (jefe["x"] + jefe["w"] // 2, jefe["y"] + jefe["h"]), via=[(1195, 540), (jefe["x"] + jefe["w"] // 2, 540)])

une(empleado, ha_ocupado, "(1,1)", centro_der(empleado), (ha_ocupado["x"], 585))
une(ocupacion, ha_ocupado, "(0,n)", centro_izq(ocupacion), (ha_ocupado["x"] + ha_ocupado["w"], 585), debil=True)
une(puesto, corresponde, "(1,1)", centro_izq(puesto), (corresponde["x"] + corresponde["w"], 585))
une(ocupacion, corresponde, "(0,n)", centro_der(ocupacion), (corresponde["x"], 585))
une(area, agrupa, "(1,1)", centro_izq(area), (agrupa["x"] + agrupa["w"], 585))
une(puesto, agrupa, "(0,n)", centro_der(puesto), (agrupa["x"], 585))

une(puesto, otorga, "(0,n)", abajo(puesto), (otorga["x"] + otorga["w"] // 2, otorga["y"]))
une(prestacion, otorga, "(0,n)", arriba(prestacion), (otorga["x"] + otorga["w"] // 2, otorga["y"] + otorga["h"]))
une(concepto, se_paga, "(1,1)", centro_der(concepto), (se_paga["x"] + se_paga["w"] // 2, se_paga["y"] + se_paga["h"]), via=[(se_paga["x"] + se_paga["w"] // 2, 1465)])
une(prestacion, se_paga, "(0,n)", centro_der(prestacion), (se_paga["x"] + se_paga["w"] // 2, se_paga["y"]), via=[(se_paga["x"] + se_paga["w"] // 2, 1015)])

une(empleado, presenta, "(1,1)", abajo(empleado, 60), (1080, presenta["y"]))
une(incidencia, presenta, "(0,n)", arriba(incidencia, 60), (1080, presenta["y"] + presenta["h"]), debil=True)
une(empleado, tiene, "(1,1)", abajo(empleado, 150), (1350, tiene["y"]), via=[(1150, 700), (1350, 700)])
une(descuento, tiene, "(0,n)", arriba(descuento, 50), (1350, tiene["y"] + tiene["h"]))
une(empleado, recibe, "(1,1)", abajo(empleado, 190), (1640, recibe["y"]), via=[(1190, 680), (1640, 680)])
une(pago, recibe, "(0,n)", arriba(pago, 60), (1640, recibe["y"] + recibe["h"]))
une(periodo, incluye, "(1,1)", arriba(periodo, 87), (1667, incluye["y"] + incluye["h"]))
une(pago, incluye, "(0,n)", centro_izq(pago), (incluye["x"], incluye["y"] + incluye["h"] // 2), via=[(1545, 985), (1545, incluye["y"] + incluye["h"] // 2)])

une(pago, detalla, "(0,n)", centro_der(pago), (detalla["x"] + detalla["w"] // 2, detalla["y"]), via=[(detalla["x"] + detalla["w"] // 2, 985)])
une(concepto, detalla, "(1,n)", centro_izq(concepto), (detalla["x"] + detalla["w"], 1465))

uid = "-".join(f"{random.getrandbits(16):04X}" for _ in range(4))
xml = ('<?xml version="1.0" encoding="UTF-8" standalone="no"?>'
       f'<DIAGRAMA ID="1" TIPO="tpConceitual" UniversalUnicID="{uid}">' + "".join(elementos) + "</DIAGRAMA>")
SALIDA.write_text(xml, encoding="utf-8")
print(f"{SALIDA.name}: {len(elementos)} figuras")
