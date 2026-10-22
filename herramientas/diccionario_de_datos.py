"""
Genera el DICCIONARIO DE DATOS (Markdown) leyendo las dos bases vivas y los scripts SQL.

    python herramientas/diccionario_de_datos.py   ->  profesional/anexos/A1_Diccionario_de_Datos.md

Qué sale de dónde:
  * tabla, área y descripción        COMMENT ON TABLE '[Área] descripción'
  * columnas, tipo, nulo, omisión    catálogo de PostgreSQL (information_schema)
  * descripción de cada columna       COMMENT ON COLUMN, o el comentario "-- ..." que la
                                      acompaña en el script de creación
  * reglas                            cada CHECK, UNIQUE y llave foránea con su verbo
  * disparadores e índices parciales  pg_trigger y pg_indexes

Así el diccionario no se escribe a mano y no se desfasa del esquema.
"""
import re
from collections import defaultdict
from pathlib import Path

import psycopg

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "profesional" / "anexos" / "A1_Diccionario_de_Datos.md"

# Orden de creación: de lo general a lo particular (cada área necesita a las anteriores)
ORDEN_AREAS = ["Parámetros", "Organización", "Archivos", "Personal", "Prestaciones", "Asistencia", "Nómina",
               "Fiscal", "Auditoría", "Acceso"]
POR_QUE_AREA = {
    "Parámetros": "Valores que fija la ley cada año (UMA, salario mínimo, tarifas). Se cargan antes que todo.",
    "Organización": "La empresa y su estructura: áreas, puestos, turnos y su certificado de sello digital.",
    "Archivos": "Referencias a los archivos del almacén en disco (el archivo no vive en la base).",
    "Personal": "El trabajador, su contrato, su historial salarial, su forma de pago y sus créditos.",
    "Prestaciones": "La política de prestaciones de la empresa y sus excepciones por puesto y por empleado.",
    "Asistencia": "El registro electrónico de jornada y las incidencias que cambian el pago.",
    "Nómina": "Periodos, recibos y sus conceptos, y la dispersión bancaria.",
    "Fiscal": "Los comprobantes fiscales (CFDI) y los correos enviados al trabajador.",
    "Auditoría": "La bitácora de cambios que escriben los disparadores.",
    "Acceso": "Base aparte nomina_acceso: usuarios, roles, permisos y bitácora de accesos.",
}
ACCION_BORRADO = {"a": "sin acción", "r": "RESTRICT", "c": "CASCADE", "n": "SET NULL", "d": "SET DEFAULT"}


def comentarios_en_sql():
    """(tabla, columna) -> texto del comentario '-- ...' escrito junto a la columna."""
    resultado = {}
    for archivo in ("01_nomina_esquema.sql", "02_nomina_auditoria.sql", "03_acceso_esquema.sql"):
        tabla = None
        for linea in (RAIZ / "bd" / archivo).read_text(encoding="utf-8").splitlines():
            inicio = re.match(r"\s*CREATE TABLE (\w+)", linea)
            if inicio:
                tabla = inicio.group(1)
                continue
            if tabla and linea.startswith(");"):
                tabla = None
                continue
            columna = re.match(r"\s+(\w+)\s+[A-Z].*--\s*(.+)$", linea)
            if tabla and columna:
                resultado[(tabla, columna.group(1))] = columna.group(2).strip()
    return resultado


def leer_base(nombre):
    with psycopg.connect(dbname=nombre, user="postgres", host="localhost") as conexion:
        tablas = {}
        for tabla, comentario in conexion.execute(
                "SELECT c.relname, coalesce(obj_description(c.oid), '') FROM pg_class c "
                "JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'public' AND c.relkind = 'r'"):
            area, descripcion = "General", comentario
            if comentario.startswith("["):
                area = comentario[1:comentario.index("]")]
                descripcion = comentario[comentario.index("]") + 1:].strip()
            tablas[tabla] = {"area": area, "descripcion": descripcion, "columnas": [], "reglas": [],
                             "filas": 0, "pk": set(), "fk": set()}
        for tabla, columna, tipo, nula, omision, comentario in conexion.execute(
                "SELECT c.relname, a.attname, format_type(a.atttypid, a.atttypmod), NOT a.attnotnull, "
                "       pg_get_expr(d.adbin, d.adrelid), col_description(c.oid, a.attnum) "
                "FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "LEFT JOIN pg_attrdef d ON d.adrelid = a.attrelid AND d.adnum = a.attnum "
                "WHERE n.nspname = 'public' AND c.relkind = 'r' AND a.attnum > 0 AND NOT a.attisdropped "
                "ORDER BY c.relname, a.attnum"):
            tablas[tabla]["columnas"].append([columna, tipo, nula, omision, comentario])
        for tabla, nombre_regla, tipo, definicion, verbo, borrado in conexion.execute(
                "SELECT c.relname, k.conname, k.contype, pg_get_constraintdef(k.oid), obj_description(k.oid), "
                "       k.confdeltype FROM pg_constraint k JOIN pg_class c ON c.oid = k.conrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'public' ORDER BY k.contype, 1, 2"):
            if tipo == "p":
                tablas[tabla]["pk"].update(re.findall(r"\w+", definicion.split("(", 1)[1]))
            if tipo == "f":
                tablas[tabla]["fk"].update(re.findall(r"\w+", definicion.split("(", 1)[1].split(")")[0]))
            tablas[tabla]["reglas"].append((tipo, nombre_regla, definicion, verbo, ACCION_BORRADO.get(borrado)))
        for tabla, indice in conexion.execute(
                "SELECT tablename, indexdef FROM pg_indexes WHERE schemaname = 'public' AND indexdef LIKE '%WHERE%'"):
            tablas[tabla]["reglas"].append(("i", "", indice.split(" USING ")[1], None, None))
        for tabla, disparador, funcion in conexion.execute(
                "SELECT c.relname, t.tgname, p.proname FROM pg_trigger t JOIN pg_class c ON c.oid = t.tgrelid "
                "JOIN pg_proc p ON p.oid = t.tgfoid WHERE NOT t.tgisinternal ORDER BY 1, 2"):
            tablas[tabla]["reglas"].append(("t", disparador, funcion, None, None))
        for tabla in tablas:
            tablas[tabla]["filas"] = conexion.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0]
    return tablas


def tipo_legible(tipo):
    return (tipo.replace("character varying", "VARCHAR").replace("character", "CHAR")
            .replace("timestamp without time zone", "TIMESTAMP").replace("time without time zone", "TIME")
            .replace("integer", "INTEGER").replace("bigint", "BIGINT").replace("smallint", "SMALLINT")
            .replace("numeric", "NUMERIC").replace("boolean", "BOOLEAN").replace("date", "DATE")
            .replace("text", "TEXT").replace("uuid", "UUID").replace("jsonb", "JSONB"))


def regla_legible(definicion):
    """
    PostgreSQL devuelve los CHECK "normalizados": estado IN ('A','B') vuelve como
    ((estado)::text = ANY ((ARRAY['A'::character varying, ...])::text[])). Se regresa a
    la forma en que se escribió, que es la que se entiende al leerla.
    """
    texto = definicion
    texto = re.sub(r"\(\((\w+)\)::text = ANY \(\(ARRAY\[(.*?)\]\)::text\[\]\)\)", r"\1 IN (\2)", texto)
    texto = re.sub(r"\((\w+) = ANY \(ARRAY\[(.*?)\]\)\)", r"\1 IN (\2)", texto)
    texto = re.sub(r"::(character varying|text|numeric|bpchar|integer|date|interval|timestamp without time zone)"
                   r"(\[\])?", "", texto)
    texto = re.sub(r"\((\w+)\)", r"\1", texto)
    texto = re.sub(r"\((-?\d+(\.\d+)?)\)", r"\1", texto)
    if texto.startswith("CHECK ((") and texto.endswith("))"):
        texto = "CHECK (" + texto[8:-2] + ")"
    return texto


def celda(texto):
    return str(texto).replace("|", "\\|").replace("\n", " ")


def seccion_tabla(nombre, tabla, comentarios_sql, numero):
    lineas = [f"### {numero} `{nombre}`", "", f"{tabla['descripcion']}  ", f"*Renglones en la base de demostración: "
              f"{tabla['filas']:,}*", "",
              "| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |", "|---|---|---|---|---|---|"]
    for columna, tipo, nula, omision, comentario in tabla["columnas"]:
        llaves = []
        if columna in tabla["pk"]:
            llaves.append("PK")
        if columna in tabla["fk"]:
            llaves.append("FK")
        descripcion = comentario or comentarios_sql.get((nombre, columna), "")
        omision = (omision or "").replace("nextval", "secuencia").replace("::character varying", "")
        if "generated" in omision.lower() or columna in tabla["pk"] and not omision:
            omision = omision or ""
        lineas.append(f"| `{columna}` | {celda(tipo_legible(tipo))} | {' '.join(llaves)} | "
                      f"{'sí' if nula else 'no'} | {celda(omision)} | {celda(descripcion)} |")
    reglas = [r for r in tabla["reglas"] if r[0] in ("c", "u", "f", "i", "t")]
    if reglas:
        lineas += ["", "**Reglas que impone la base:**", ""]
        for tipo, nombre_regla, definicion, verbo, borrado in reglas:
            if tipo == "c":
                lineas.append(f"- Verificación: `{regla_legible(definicion)}`")
            elif tipo == "u":
                lineas.append(f"- Único: `{definicion}`")
            elif tipo == "f":
                lineas.append(f"- Relación «{verbo or 'tiene'}»: `{definicion}` (al borrar el padre: {borrado})")
            elif tipo == "i":
                lineas.append(f"- Índice único parcial: `{definicion}`")
            elif tipo == "t":
                lineas.append(f"- Disparador `{nombre_regla}` → función `{definicion}()`")
    lineas.append("")
    return lineas


def main():
    comentarios_sql = comentarios_en_sql()
    tablas = leer_base("nomina")
    tablas.update(leer_base("nomina_acceso"))
    por_area = defaultdict(list)
    for nombre, tabla in tablas.items():
        por_area[tabla["area"]].append(nombre)

    lineas = ["---", 'title: "Anexo A1 · Diccionario de datos"',
              'subtitle: "Raya · bases nomina y nomina_acceso"',
              'author: "Raya Software · Claude Opus 5.5 (Anthropic)"',
              'date: "Generado automáticamente desde la base de datos · documento RS-NOM-A1"', "toc: true", "---", "",
              "# Cómo leer este anexo", "",
              "Cada tabla aparece con sus columnas, el tipo de dato, si es llave primaria (PK) o foránea (FK), si "
              "admite nulos y su valor por omisión. Debajo se listan las **reglas que impone la propia base de "
              "datos**: verificaciones (`CHECK`), unicidad, relaciones con su verbo y su comportamiento al borrar, "
              "índices únicos parciales y disparadores. Que la regla esté en la base y no solo en la aplicación "
              "significa que **ningún** programa, ni siquiera una consulta escrita a mano, puede saltársela.", "",
              "Las áreas aparecen en el **orden en que se llenan**: de lo general (parámetros de ley, la empresa) "
              "a lo particular (recibos, comprobantes).", ""]
    numero_area = 0
    for area in ORDEN_AREAS + sorted(set(por_area) - set(ORDEN_AREAS)):
        if area not in por_area:
            continue
        numero_area += 1
        lineas += [f"# {numero_area}. Área {area}", "", POR_QUE_AREA.get(area, ""), "",
                   "| Tabla | Descripción | Columnas |", "|---|---|---|"]
        for nombre in sorted(por_area[area]):
            lineas.append(f"| `{nombre}` | {celda(tablas[nombre]['descripcion'])} | {len(tablas[nombre]['columnas'])} |")
        lineas.append("")
        for numero_tabla, nombre in enumerate(sorted(por_area[area]), start=1):
            lineas += seccion_tabla(nombre, tablas[nombre], comentarios_sql, f"{numero_area}.{numero_tabla}")
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text("\n".join(lineas), encoding="utf-8")
    print("Diccionario:", DESTINO.relative_to(RAIZ), f"({len(tablas)} tablas)")


if __name__ == "__main__":
    main()
