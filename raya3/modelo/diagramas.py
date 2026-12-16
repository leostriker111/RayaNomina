"""
Dibuja el diagrama entidad-relación de Raya 3.0 LEYENDO LA BASE raya3 (así nunca se queda
atrás del esquema). Sale en dos versiones, cada una con TODAS las tablas en un solo dibujo:

  * raya3_er_completo       cada tabla con todas sus columnas, tipo y marcas PK / FK / UQ
  * raya3_er_simplificado   cada tabla solo con su llave primaria, para ver las relaciones

    python raya3/modelo/diagramas.py          -> raya3/modelo/*.dot, *.svg, *.png

Notación pata de gallo, en negro y gris para imprimir:
    ──┤├    exactamente uno         ──o┤   cero o uno
    ──o<    cero o muchos
De dónde sale cada cosa:
  * los verbos:      COMMENT ON CONSTRAINT ... IS 'agrupa | pertenece a'   (bd/02_tablas.sql)
                     se leen padre -> hija | hija -> padre
  * lado del padre:  la FK es NOT NULL -> exactamente uno; si acepta NULL -> cero o uno
  * lado del hijo:   la FK sola es UNIQUE -> cero o uno (1:1); si no, cero o muchos
  * entidad débil:   su llave primaria incluye la FK de su dueño -> marco doble
Necesita Graphviz (dot) en el PATH.
"""
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import psycopg

SALIDA = Path(__file__).resolve().parent
LETRA = "Helvetica"
GRIS = "#555555"


COMPUESTOS = {"empleado": "compuestos: nombre (nombres, primer_apellido, segundo_apellido)<BR/>"
                          "domicilio (calle, numero_exterior, numero_interior, colonia,<BR/>"
                          "codigo_postal, municipio, entidad)"}


def leer_base():
    with psycopg.connect(host="localhost", dbname="raya3", user="postgres") as c:
        columnas = c.execute("""
            SELECT table_name, column_name, data_type, character_maximum_length, numeric_precision,
                   numeric_scale, is_nullable = 'YES', table_schema
              FROM information_schema.columns
             WHERE table_schema IN ('public', 'seguridad')
               AND (table_schema, table_name) IN (SELECT table_schema, table_name FROM information_schema.tables
                                                   WHERE table_type = 'BASE TABLE')
             ORDER BY table_schema DESC, table_name, ordinal_position""").fetchall()
        llaves = c.execute("""
            SELECT conrelid::regclass::text, a.attname, contype, conname
              FROM pg_constraint con
              JOIN pg_attribute a ON a.attrelid = con.conrelid AND a.attnum = ANY (con.conkey)
             WHERE contype IN ('p', 'u') AND connamespace::regnamespace::text IN ('public', 'seguridad')""").fetchall()
        foraneas = c.execute("""
            SELECT conrelid::regclass::text, a.attname, confrelid::regclass::text, a.attnotnull,
                   coalesce(obj_description(con.oid, 'pg_constraint'), '')
              FROM pg_constraint con
              JOIN pg_attribute a ON a.attrelid = con.conrelid AND a.attnum = con.conkey[1]
             WHERE con.contype = 'f' ORDER BY 1, 2""").fetchall()
    sin_esquema = lambda t: t.split(".")[-1]   # seguridad.usuario -> usuario
    columnas = [(c[0], *c[1:]) for c in columnas]
    llaves = [(sin_esquema(t), *r) for t, *r in llaves]
    foraneas = [(sin_esquema(t), col, sin_esquema(d), nn, v) for t, col, d, nn, v in foraneas]
    return columnas, llaves, foraneas


def tipo(fila):
    t, largo, precision, escala = fila[2], fila[3], fila[4], fila[5]
    nombres = {"character varying": "VARCHAR", "character": "CHAR", "integer": "INTEGER", "smallint": "SMALLINT",
               "bigint": "BIGINT", "numeric": "NUMERIC", "boolean": "BOOLEAN", "date": "DATE", "text": "TEXT",
               "timestamp without time zone": "TIMESTAMP", "jsonb": "JSONB"}
    n = nombres.get(t, t.upper())
    if largo:
        return f"{n}({largo})"
    if t == "numeric" and precision:
        return f"{n}({precision},{escala})"
    return n


def nodo(tabla, renglones, debil, pie=""):
    """Tabla HTML de Graphviz: encabezado gris y un renglón por columna. Débil = marco doble."""
    filas = "".join(f'<TR><TD ALIGN="LEFT" PORT="{p}">{t}</TD></TR>' for p, t in renglones)
    if pie:
        filas += f'<TR><TD ALIGN="LEFT"><FONT POINT-SIZE="8" COLOR="{GRIS}">{pie}</FONT></TD></TR>'
    titulo = f"<B>{escape(tabla)}</B>" + (f'<BR/><FONT POINT-SIZE="8">entidad débil</FONT>' if debil else "")
    tabla_html = (f'<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" COLOR="black">'
                  f'<TR><TD BGCOLOR="#DDDDDD">{titulo}</TD></TR>{filas}</TABLE>')
    if debil:   # un marco alrededor del marco: el doble rectángulo de la entidad débil
        tabla_html = f'<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="2" CELLPADDING="0"><TR><TD>{tabla_html}</TD></TR></TABLE>'
    return f"  {tabla} [label=<{tabla_html}>];"


def encabezado(titulo):
    return ("digraph G {\n"
            f'  graph [rankdir=LR, nodesep=0.3, ranksep=0.7, splines=spline, fontname="{LETRA}", label="{titulo}", '
            f'labelloc=t, fontsize=20, pad=0.3, newrank=true];\n'
            f'  node [shape=plain, fontname="{LETRA}", fontsize=10];\n'
            f'  edge [dir=both, fontname="{LETRA}", fontsize=9, fontcolor="{GRIS}", color="black", penwidth=0.9];\n')


def bloques(esquema_de, cuerpo_de):
    """Las tablas de cada esquema en su propio recuadro: SEGURIDAD a la izquierda, NÓMINA a la derecha."""
    texto = ""
    for esquema, titulo in (("seguridad", "esquema seguridad · quién entra y qué hizo"),
                            ("public", "esquema public · la nómina")):
        texto += (f'  subgraph cluster_{esquema} {{ label="{titulo}"; fontsize=13; style=dashed; color="{GRIS}";\n')
        texto += "\n".join(cuerpo_de[t] for t in cuerpo_de if esquema_de[t] == esquema) + "\n  }\n"
    return texto


def lineas(fk, unicas, esquema_de):
    texto = ""
    for (t, col), (destino, notnull, verbos) in fk.items():
        padre = "teetee" if notnull else "teeodot"                 # NOT NULL -> exactamente uno
        hijo = "teeodot" if (t, col) in unicas else "crowodot"     # UNIQUE sola -> 1:1; si no 1:N
        ida, _, regreso = verbos.partition("|")
        etiqueta = f"{ida.strip()} /\\n{regreso.strip()}" if regreso else ida.strip()
        if (esquema_de[t] == "seguridad" and esquema_de[destino] == "public") or destino == "concepto":
            # se dibujan al revés para que el dibujo no se enrede: el puente usuario -> empleado
            # (así SEGURIDAD queda aparte) y el catálogo concepto (así queda a la derecha, junto al pago)
            texto += f'  {t} -> {destino} [arrowtail={hijo}, arrowhead={padre}, label="{escape(etiqueta)}"];\n'
        else:
            texto += f'  {destino} -> {t} [arrowtail={padre}, arrowhead={hijo}, label="{escape(etiqueta)}"];\n'
    return texto


def dibujar(nombre, cuerpo):
    dot = SALIDA / f"{nombre}.dot"
    dot.write_text(cuerpo, encoding="utf-8")
    for formato in ("svg", "png"):
        extra = ["-Gdpi=110"] if formato == "png" else []
        subprocess.run(["dot", f"-T{formato}", *extra, str(dot), "-o", str(SALIDA / f"{nombre}.{formato}")], check=True)
    print(f"  {nombre}: dot, svg, png")


def main():
    columnas, llaves, foraneas = leer_base()
    esquema_de = {c[0]: c[7] for c in columnas}
    tablas = list(dict.fromkeys(c[0] for c in columnas))
    pk = {(t, c) for t, c, k, _ in llaves if k == "p"}
    por_restriccion = {}
    for t, c, k, n in llaves:
        por_restriccion.setdefault((t, k, n), []).append(c)
    # una columna es "única por sí sola" si es la PK de una columna o tiene su UNIQUE de una columna
    unicas = {(t, cols[0]) for (t, _, _), cols in por_restriccion.items() if len(cols) == 1}
    uq = {(t, cols[0]) for (t, k, _), cols in por_restriccion.items() if k == "u" and len(cols) == 1}
    uq_compuestas = {}
    for (t, k, _), cols in por_restriccion.items():
        if k == "u" and len(cols) > 1:
            uq_compuestas.setdefault(t, []).append("UNIQUE (" + ", ".join(cols) + ")")
    fk = {(t, c): (destino, notnull, verbo) for t, c, destino, notnull, verbo in foraneas}
    # débil: su PK tiene más de una columna, una es FK y además tiene columnas propias en la PK
    debiles = {t for t in tablas
               if any((t, c) in fk for c in [c for (tt, c) in pk if tt == t])
               and any((t, c) not in fk for c in [c for (tt, c) in pk if tt == t])}

    # ------------------------------------------------------------------ completo
    cuerpo_de = {}
    for t in tablas:
        renglones = []
        for fila in [c for c in columnas if c[0] == t]:
            col = fila[1]
            marcas = [m for m, ok in (("PK", (t, col) in pk), ("FK", (t, col) in fk), ("UQ", (t, col) in uq)) if ok]
            texto = (f'<B>{"·".join(marcas)}</B> ' if marcas else "") + escape(col) \
                + f' <FONT COLOR="{GRIS}">{tipo(fila)}{"" if fila[6] else " NN"}</FONT>'
            renglones.append((col, texto))
        pie = "<BR/>".join(uq_compuestas.get(t, []) + ([COMPUESTOS[t]] if t in COMPUESTOS else []))
        cuerpo_de[t] = nodo(t, renglones, t in debiles, pie)
    dibujar("raya3_er_completo", encabezado("Raya 3.0 · diagrama entidad-relación completo (base raya3)")
            + bloques(esquema_de, cuerpo_de) + lineas(fk, unicas, esquema_de) + "}\n")

    # ------------------------------------------------------------- simplificado
    cuerpo_de = {}
    for t in tablas:
        llave = [c[1] for c in columnas if c[0] == t and (t, c[1]) in pk]
        renglones = [(c, f"<U>{escape(c)}</U>") for c in llave]
        cuerpo_de[t] = nodo(t, renglones, t in debiles)
    dibujar("raya3_er_simplificado", encabezado("Raya 3.0 · diagrama entidad-relación simplificado")
            + bloques(esquema_de, cuerpo_de) + lineas(fk, unicas, esquema_de) + "}\n")


if __name__ == "__main__":
    sys.exit(main())
