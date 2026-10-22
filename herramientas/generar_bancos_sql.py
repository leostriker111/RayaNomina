"""
Convierte el catálogo oficial c_Banco del SAT (escolar/fuentes_oficiales/sat/catalogos/c_Banco.csv,
extraído de catNomina.xls) en bd/05b_bancos_sat.sql.

    python herramientas/generar_bancos_sql.py

Solo se cargan los bancos vigentes (sin fecha de fin de vigencia).
"""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = RAIZ / "escolar" / "fuentes_oficiales" / "sat" / "catalogos" / "c_Banco.csv"
DESTINO = RAIZ / "bd" / "05b_bancos_sat.sql"


def texto_sql(valor):
    return "'" + valor.replace("'", "''") + "'"


renglones = []
with open(ORIGEN, encoding="utf-8-sig") as archivo:
    for fila in csv.reader(archivo):
        clave = fila[0].strip()
        # Las filas de datos empiezan con un número ("2.0", "12.0"); los encabezados no.
        if not clave.replace(".", "").isdigit():
            continue
        # El renglón de "Versión / Revisión" también empieza con números: no trae nombre de banco.
        if fila[1].strip().replace(".", "").isdigit():
            continue
        fin_vigencia = fila[4].strip() if len(fila) > 4 else ""
        if fin_vigencia:
            continue
        clave = f"{int(float(clave)):03d}"
        renglones.append(f"    ({texto_sql(clave)}, {texto_sql(fila[1].strip())}, {texto_sql(fila[2].strip())})")

with open(DESTINO, "w", encoding="utf-8") as salida:
    salida.write("-- Catálogo c_Banco del SAT (generado por herramientas/generar_bancos_sql.py; no editar)\n")
    salida.write("\\connect nomina\n\nINSERT INTO banco (clave, nombre_corto, razon_social) VALUES\n")
    salida.write(",\n".join(renglones) + ";\n")
print(f"{len(renglones)} bancos vigentes -> {DESTINO.name}")
