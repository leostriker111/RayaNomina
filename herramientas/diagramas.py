"""
Dibuja los diagramas de datos de Raya LEYENDO LA BASE (así nunca se quedan atrás del esquema):

  * ER_conceptual   entidades con sus atributos (sin llaves foráneas) y cada relación con su VERBO
  * relacional      tablas con todas sus columnas, tipo, PK/FK/UQ y la línea de cada llave foránea

    python herramientas/diagramas.py            -> diagramas/datos/*.dot, *.svg, *.pdf

Notación pata de gallo (la que pidió el cliente), en negro y gris para imprimir:
    ──┤├    exactamente uno         ──o┤   cero o uno
    ──<     muchos (con o al lado: cero o muchos)
De dónde sale cada cosa:
  * el verbo de una relación:   COMMENT ON CONSTRAINT ... IS 'agrupa'   (bd/02_tablas.sql)
  * lado del padre:             la FK es NOT NULL -> exactamente uno; si acepta NULL -> cero o uno
  * lado del hijo:              la FK además es UNIQUE -> cero o uno (1:1); si no, cero o muchos
Necesita Graphviz (dot) en el PATH.
"""
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import psycopg

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "diagramas" / "datos"
LETRA = "Helvetica"
GRIS = "#555555"

# Dónde va cada tabla (rank de Graphviz) para que el dibujo se lea de izquierda a derecha:
# catálogos -> personas -> la semana -> el recibo
GRUPOS = [["area", "puesto"], ["empleado", "usuario"], ["descuento", "incidencia", "periodo"],
          ["recibo"], ["desglose", "concepto"], ["bitacora"]]


def leer_base():
    with psycopg.connect(host="localhost", dbname="raya", user="postgres") as c:
        columnas = c.execute("""
            SELECT table_name, column_name, data_type, character_maximum_length, numeric_precision, numeric_scale,
                   is_nullable = 'YES' AS nulo
            FROM information_schema.columns WHERE table_schema = 'public'
              AND table_name IN (SELECT table_name FROM information_schema.tables
                                 WHERE table_schema = 'public' AND table_type = 'BASE TABLE')
            ORDER BY table_name, ordinal_position""").fetchall()
        llaves = c.execute("""
            SELECT tc.table_name, kcu.column_name, tc.constraint_type, tc.constraint_name
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu USING (constraint_name, table_schema)
            WHERE tc.table_schema = 'public' AND tc.constraint_type IN ('PRIMARY KEY', 'UNIQUE')""").fetchall()
        foraneas = c.execute("""
            SELECT conrelid::regclass::text, a.attname, confrelid::regclass::text, a.attnotnull,
                   coalesce(obj_description(con.oid, 'pg_constraint'), '')
            FROM pg_constraint con JOIN pg_attribute a ON a.attrelid = con.conrelid AND a.attnum = con.conkey[1]
            WHERE con.contype = 'f' ORDER BY 1, 2""").fetchall()
    return columnas, llaves, foraneas


def tipo(fila):
    _, _, t, largo, precision, escala, _ = fila
    nombres = {"character varying": "VARCHAR", "character": "CHAR", "integer": "INTEGER", "smallint": "SMALLINT",
               "bigint": "BIGINT", "numeric": "NUMERIC", "boolean": "BOOLEAN", "date": "DATE", "text": "TEXT",
               "timestamp without time zone": "TIMESTAMP", "uuid": "UUID", "jsonb": "JSONB"}
    n = nombres.get(t, t.upper())
    if largo:
        return f"{n}({largo})"
    if t == "numeric" and precision:
        return f"{n}({precision},{escala})"
    return n


def nodo(tabla, renglones, titulo_extra="", pie=""):
    """Tabla HTML de Graphviz: encabezado gris oscuro y un renglón por columna/atributo."""
    filas = "".join(f'<TR><TD ALIGN="LEFT" PORT="{p}">{t}</TD></TR>' for p, t in renglones)
    if pie:
        filas += f'<TR><TD ALIGN="LEFT"><FONT POINT-SIZE="8" COLOR="{GRIS}">{pie}</FONT></TD></TR>'
    return (f'  {tabla} [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" COLOR="black">'
            f'<TR><TD BGCOLOR="#DDDDDD"><B>{escape(tabla)}</B>{titulo_extra}</TD></TR>{filas}</TABLE>>];')


def extremos(nulo, unica):
    padre = "teetee" if nulo is False else "teeodot"            # NOT NULL -> exactamente uno
    hijo = "teeodot" if unica else "crowodot"                    # UNIQUE -> 1:1, si no 1:N
    return padre, hijo


def dibujar(nombre, cuerpo):
    SALIDA.mkdir(parents=True, exist_ok=True)
    dot = SALIDA / f"{nombre}.dot"
    dot.write_text(cuerpo, encoding="utf-8")
    for formato in ("svg", "pdf"):
        subprocess.run(["dot", f"-T{formato}", str(dot), "-o", str(SALIDA / f"{nombre}.{formato}")], check=True)
    print(f"  {nombre}: dot, svg, pdf")


def encabezado(titulo):
    return ("digraph G {\n"
            f'  graph [rankdir=LR, nodesep=0.45, ranksep=1.1, splines=spline, fontname="{LETRA}", label="{titulo}", '
            f'labelloc=t, fontsize=18, pad=0.3];\n'
            f'  node [shape=plain, fontname="{LETRA}", fontsize=10];\n'
            f'  edge [dir=both, fontname="{LETRA}", fontsize=9, fontcolor="{GRIS}", color="black", penwidth=0.9];\n')


def rangos(tablas):
    texto = ""
    for grupo in GRUPOS:
        presentes = [t for t in grupo if t in tablas]
        if presentes:
            texto += "  { rank=same; " + "; ".join(presentes) + "; }\n"
    return texto


def main():
    columnas, llaves, foraneas = leer_base()
    tablas = sorted({c[0] for c in columnas})
    pk = {(t, c) for t, c, k, _ in llaves if k == "PRIMARY KEY"}
    # UNIQUE de UNA columna se marca en la columna; las compuestas van como nota al pie de la tabla
    por_restriccion = {}
    for t, c, k, n in llaves:
        if k == "UNIQUE":
            por_restriccion.setdefault((t, n), []).append(c)
    uq = {(t, cols[0]) for (t, _), cols in por_restriccion.items() if len(cols) == 1}
    uq_compuestas = {}
    for (t, _), cols in por_restriccion.items():
        if len(cols) > 1:
            uq_compuestas.setdefault(t, []).append("UNIQUE (" + ", ".join(cols) + ")")
    fk = {(t, c): (destino, notnull, verbo) for t, c, destino, notnull, verbo in foraneas}

    # ---------------------------------------------------------------- relacional
    cuerpo = encabezado("Raya 2.0 · modelo relacional (base raya, PostgreSQL)")
    for t in tablas:
        renglones = []
        for fila in [c for c in columnas if c[0] == t]:
            col = fila[1]
            marcas = [m for m, ok in (("PK", (t, col) in pk), ("FK", (t, col) in fk), ("UQ", (t, col) in uq)) if ok]
            texto = (f'<B>{"·".join(marcas)}</B> ' if marcas else "") + escape(col) \
                + f' <FONT COLOR="{GRIS}">{tipo(fila)}{"" if fila[6] else " NN"}</FONT>'
            renglones.append((col, texto))
        cuerpo += nodo(t, renglones, pie="<BR/>".join(uq_compuestas.get(t, []))) + "\n"
    for (t, col), (destino, notnull, verbo) in fk.items():
        padre, hijo = extremos(not notnull if False else (False if notnull else None), (t, col) in uq)
        cuerpo += (f'  {destino} -> {t} [arrowtail={padre}, arrowhead={hijo}, '
                   f'xlabel="{escape(verbo)}"];\n')
    cuerpo += "}\n"
    dibujar("relacional", cuerpo)

    # ------------------------------------------------------------- E-R conceptual
    # Entidades con sus atributos propios: sin llaves foráneas (esas son del modelo lógico).
    cuerpo = encabezado("Raya 2.0 · modelo entidad-relación (conceptual)")
    for t in tablas:
        renglones = []
        for fila in [c for c in columnas if c[0] == t]:
            col = fila[1]
            if (t, col) in fk:
                continue
            texto = f"<U>{escape(col)}</U>" if (t, col) in pk else escape(col)
            if fila[6]:
                texto += f' <FONT COLOR="{GRIS}">(opcional)</FONT>'
            renglones.append((col, texto))
        extra = f'<BR/><FONT POINT-SIZE="8" COLOR="{GRIS}">entidad asociativa recibo–concepto</FONT>' if t == "desglose" else ""
        cuerpo += nodo(t.upper(), renglones, extra) + "\n"
    for (t, col), (destino, notnull, verbo) in fk.items():
        padre, hijo = extremos(False if notnull else None, (t, col) in uq)
        cuerpo += (f'  {destino.upper()} -> {t.upper()} [arrowtail={padre}, arrowhead={hijo}, '
                   f'xlabel="{escape(verbo)}"];\n')
    cuerpo += "}\n"
    dibujar("ER_conceptual", cuerpo)


if __name__ == "__main__":
    sys.exit(main())
