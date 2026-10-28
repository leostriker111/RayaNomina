"""
Genera el MODELO CONCEPTUAL (Entidad-Relación) del núcleo de Raya como archivo de
brModelo, la herramienta CASE de la materia:  case/raya_conceptual.xml

    python case/generar_conceptual.py

Por qué un script y no dibujarlo a mano: el modelo queda como texto, se revisa en git
y se regenera igual cada vez. brModelo lo abre con Arquivo > Abrir (filtro
"BrModelo(xml)"); desde ahí se convierte a modelo lógico y a SQL con sus propios
botones (la guía escolar/demo/Guia_herramienta_CASE.pdf lo muestra paso a paso).

Por qué solo el NÚCLEO (9 de las 34 tablas de nomina): es lo que se explica en la
exposición —quién trabaja dónde, en qué periodo cobra y cómo se desglosa su recibo—.
Las 34 tablas completas están en el diagrama E-R de diagramas/datos (R1 y R2), que se
dibuja leyendo la base viva.

Lo que este modelo NO tiene, a propósito, porque es conceptual:
  * llaves foráneas (id_area dentro de empleado): eso lo decide la conversión al
    modelo lógico, que la hace brModelo, no nosotros.
  * la tabla recibo_concepto: aquí es la RELACIÓN N:M "desglosa" con sus atributos
    (importes); la herramienta CASE la vuelve tabla.
  * empleado.id_empresa: en la base existe para filtrar rápido por empresa, pero
    conceptualmente se deduce del área (área -> empresa); dibujarla sería redundante.

Cardinalidades en notación de Heuser (la de brModelo): el par (mín,máx) junto a una
entidad E dice con cuántas ocurrencias de E se asocia UNA ocurrencia de la otra.
Ej.: EMPRESA (1,1) —organiza— (1,n) AREA: cada área es de exactamente una empresa;
cada empresa tiene de 1 a n áreas.
"""
import random
from pathlib import Path
from xml.sax.saxutils import escape

SALIDA = Path(__file__).resolve().parent / "raya_conceptual.xml"

# Códigos de cardinalidad de brModelo (enum TiposCard: C11, C01, C1N, C0N)
CARD = {"(1,1)": 0, "(0,1)": 1, "(1,n)": 2, "(0,n)": 3}

ENT_W, ENT_H = 150, 50          # tamaño de una entidad
REL_W, REL_H = 110, 60          # tamaño de un rombo de relación
PASO_ATR = 20                   # separación vertical entre atributos

_ids = iter(range(2, 10_000))   # el 1 es el propio DIAGRAMA
elementos = []                  # XML de cada figura, en orden


def _base(texto, bounds, dicc="", obs=""):
    x, y, w, h = bounds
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
    pts = "".join(f'<Ponto Left="{px}" Top="{py}"/>' for px, py in puntos)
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


def entidad(nombre, x, y, dicc):
    id_ = next(_ids)
    elementos.append(
        f'<Entidade ID="{id_}">' + _base(nombre, (x, y, ENT_W, ENT_H), dicc)
        + '<AtributosOcultos Valor=""/></Entidade>'
    )
    return {"id": id_, "x": x, "y": y, "w": ENT_W, "h": ENT_H}


def relacion(nombre, x, y, dicc):
    id_ = next(_ids)
    ancho = max(REL_W, 9 * len(nombre) + 16)
    elementos.append(
        f'<Relacionamento ID="{id_}">' + _base(nombre, (x, y, ancho, REL_H), dicc)
        + "</Relacionamento>"
    )
    return {"id": id_, "x": x, "y": y, "w": ancho, "h": REL_H}


def atributos(dueno, lista, lado):
    """
    Dibuja los atributos como un "peine" bajo (o sobre) su dueño.
      lista: tuplas (nombre, tipo). Un nombre con * es IDENTIFICADOR.
      lado:  "izq" / "der" = columna bajo el dueño, pegada a ese borde;
             "arriba"      = columna sobre el dueño, borde izquierdo.
    """
    x, y, w, h = dueno["x"], dueno["y"], dueno["w"], dueno["h"]
    espina = x + 12 if lado in ("izq", "arriba") else x + w - 12
    for i, (nombre, tipo) in enumerate(lista):
        ident = nombre.startswith("*")
        nombre = nombre.lstrip("*")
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
            '<Opcional Valor="false"/><Multivalorado Valor="false"/>'
            '<CardMinFromString Valor="1"/><CardMaxFromString Valor="n"/>'
            f'<TipoAtributo Valor="{escape(tipo)}"/></Atributo>'
        )
        _ligacao(id_, dueno["id"], [(left - 3, top + 4), (espina, top + 4), fin])


def une(ent, rel, card, desde, hasta):
    """Liga entidad -> relación con su cardinalidad (del lado de la entidad)."""
    _ligacao(ent["id"], rel["id"], [desde, hasta], card)


# =============================================================================
#  EL MODELO (los nombres son los de la base nomina)
#  Arriba la estructura de la empresa; en medio el trabajador; a la derecha la nómina.
#
#                 AREA ──organiza── EMPRESA ──abre── PERIODO
#               ╱                      │                │
#       adscribe                    define           incluye
#               ╲                      │                │
#                 EMPLEADO ──ocupa──  PUESTO           RECIBO ──desglosa── CONCEPTO
#                    │   └──────────cobra───────────────┘
#                 presenta
#                    │
#                INCIDENCIA ──clasifica── TIPO_INCIDENCIA
#
# "adscribe" va por la izquierda para dejar libre el espacio sobre EMPLEADO, donde van
# sus atributos; así ninguna línea pasa encima de un texto.
# =============================================================================
area     = entidad("AREA", 280, 300, "Departamento o sucursal; también es centro de costo")
organiza = relacion("organiza", 530, 295, "Una empresa se divide en áreas")
empresa  = entidad("EMPRESA", 760, 300, "Patrón que paga la nómina (Teocintle Panadería)")
abre     = relacion("abre", 1030, 295, "La empresa abre un periodo de pago por semana o quincena")
periodo  = entidad("PERIODO", 1260, 300, "Semana o quincena de pago, con su estado (abierto, calculado, autorizado...)")

adscribe = relacion("adscribe", 60, 470, "Cada trabajador pertenece a un área")
define   = relacion("define", 780, 470, "La empresa define su catálogo de puestos")
incluye  = relacion("incluye", 1280, 470, "Un periodo tiene un recibo por trabajador")

empleado = entidad("EMPLEADO", 280, 640, "Trabajador con su RFC, CURP y NSS validados por dígito verificador")
ocupa    = relacion("ocupa", 530, 635, "Cada trabajador ocupa un puesto")
puesto   = entidad("PUESTO", 760, 640, "Puesto con su rango de salario y su riesgo de trabajo")
recibo   = entidad("RECIBO", 1260, 640, "Recibo de nómina de un trabajador en un periodo: totales y neto")
desglosa = relacion("desglosa", 1510, 635, "N:M: un recibo lleva varios conceptos y un concepto sale en muchos recibos")
concepto = entidad("CONCEPTO", 1760, 640, "Percepción o deducción del catálogo del SAT (sueldo, ISR, IMSS...)")
cobra    = relacion("cobra", 780, 860, "Un trabajador cobra un recibo en cada periodo")

presenta = relacion("presenta", 300, 860, "Lo que le pasa a un trabajador: faltas, horas extra, incapacidades")
incidenc = entidad("INCIDENCIA", 280, 1030, "Hecho que cambia el pago; la captura un supervisor y la aprueba RH")
clasific = relacion("clasifica", 530, 1025, "Cada incidencia es de un tipo del catálogo")
tipo     = entidad("TIPO_INCIDENCIA", 760, 1030, "Catálogo: falta, retardo, horas extra, vacaciones...")

atributos(area, [("*id_area", "INTEGER"), ("clave", "VARCHAR(10)"), ("nombre", "VARCHAR(80)"),
                 ("es_centro_costo", "BOOLEAN")], "arriba")
atributos(empresa, [("*id_empresa", "INTEGER"), ("rfc", "CHAR(12)"), ("razon_social", "VARCHAR(200)"),
                    ("registro_patronal", "CHAR(11)"), ("prima_riesgo", "NUMERIC(7,5)"),
                    ("tasa_isn", "NUMERIC(4,2)")], "arriba")
atributos(periodo, [("*id_periodo", "INTEGER"), ("periodicidad_pago", "CHAR(2)"), ("anio", "SMALLINT"),
                    ("numero", "SMALLINT"), ("fecha_inicio", "DATE"), ("fecha_fin", "DATE"),
                    ("fecha_pago", "DATE"), ("estado", "VARCHAR(16)")], "arriba")
atributos(empleado, [("*id_empleado", "INTEGER"), ("numero_empleado", "VARCHAR(10)"), ("nombre", "VARCHAR(60)"),
                     ("primer_apellido", "VARCHAR(60)"), ("rfc", "CHAR(13)"), ("curp", "CHAR(18)"),
                     ("nss", "CHAR(11)"), ("fecha_ingreso", "DATE")], "arriba")
atributos(puesto, [("*id_puesto", "INTEGER"), ("nombre", "VARCHAR(80)"), ("riesgo_puesto", "CHAR(2)"),
                   ("salario_minimo", "NUMERIC(10,2)"), ("salario_maximo", "NUMERIC(10,2)")], "der")
atributos(recibo, [("*id_recibo", "INTEGER"), ("dias_pagados", "NUMERIC(4,1)"), ("salario_diario", "NUMERIC(10,2)"),
                   ("total_percepciones", "NUMERIC(12,2)"), ("total_deducciones", "NUMERIC(12,2)"),
                   ("neto", "NUMERIC(12,2)")], "izq")
atributos(concepto, [("*clave", "VARCHAR(20)"), ("nombre", "VARCHAR(80)"), ("tipo", "VARCHAR(10)"),
                     ("clave_sat", "CHAR(3)")], "der")
# Atributos de la RELACIÓN N:M: no son del recibo ni del concepto, son de "este concepto en este recibo"
atributos(desglosa, [("importe_gravado", "NUMERIC(12,2)"), ("importe_exento", "NUMERIC(12,2)"),
                     ("cantidad", "NUMERIC(8,2)")], "der")
atributos(incidenc, [("*id_incidencia", "INTEGER"), ("fecha", "DATE"), ("cantidad", "NUMERIC(6,2)"),
                     ("monto", "NUMERIC(10,2)"), ("estado", "VARCHAR(9)")], "der")
atributos(tipo, [("*clave", "VARCHAR(20)"), ("nombre", "VARCHAR(60)"), ("efecto", "VARCHAR(14)"),
                 ("unidad", "VARCHAR(5)")], "der")

# Relaciones y cardinalidades (el par va junto a la entidad; ver docstring)
une(empresa,  organiza, "(1,1)", (760, 325), (640, 325))
une(area,     organiza, "(1,n)", (430, 325), (530, 325))
une(empresa,  abre,     "(1,1)", (910, 325), (1030, 325))
une(periodo,  abre,     "(0,n)", (1260, 325), (1140, 325))
une(area,     adscribe, "(1,1)", (280, 325), (115, 470))
une(empleado, adscribe, "(0,n)", (280, 665), (115, 530))
une(empresa,  define,   "(1,1)", (835, 350), (835, 470))
une(puesto,   define,   "(1,n)", (835, 640), (835, 530))
une(periodo,  incluye,  "(1,1)", (1335, 350), (1335, 470))
une(recibo,   incluye,  "(0,n)", (1335, 640), (1335, 530))
une(puesto,   ocupa,    "(1,1)", (760, 665), (640, 665))
une(empleado, ocupa,    "(0,n)", (430, 665), (530, 665))
une(recibo,   desglosa, "(0,n)", (1410, 665), (1510, 665))
une(concepto, desglosa, "(1,n)", (1760, 665), (1620, 665))
une(empleado, cobra,    "(1,1)", (420, 690), (780, 890))
une(recibo,   cobra,    "(0,n)", (1270, 690), (890, 890))
une(empleado, presenta, "(1,1)", (355, 690), (355, 860))
une(incidenc, presenta, "(0,n)", (355, 1030), (355, 920))
une(tipo,     clasific, "(1,1)", (760, 1055), (640, 1055))
une(incidenc, clasific, "(0,n)", (430, 1055), (530, 1055))


uid = "-".join(f"{random.getrandbits(16):04X}" for _ in range(4))
xml = ('<?xml version="1.0" encoding="UTF-8" standalone="no"?>'
       f'<DIAGRAMA ID="1" TIPO="tpConceitual" UniversalUnicID="{uid}">' + "".join(elementos) + "</DIAGRAMA>")
SALIDA.write_text(xml, encoding="utf-8")
print(f"{SALIDA.name}: {len(elementos)} figuras")
