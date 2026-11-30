"""
Escribe, LEYENDO EL CÓDIGO (así los números de línea nunca mienten):

  * escolar/07_Guia_para_leer_el_codigo.md   dónde está cada cosa: archivo, línea y para qué sirve
  * bd/07_consultas_utiles.sql               las consultas útiles de consultas.CONSULTAS_UTILES en un .sql

    python herramientas/guia_codigo.py
"""
import ast
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "app"))

from raya import consultas  # noqa: E402

ORDEN = [  # (archivo, para qué sirve) en el orden en que conviene leerlos
    ("app/raya_app.py", "Arranque: abre la ventana."),
    ("app/raya/config.py", "A qué base se conecta y dónde guarda los PDF, el archivo del banco y los correos."),
    ("app/raya/bd.py", "Las tres funciones para hablar con PostgreSQL: consultar, consultar_uno y transaccion."),
    ("app/raya/consultas.py", "TODO el SQL de la aplicación, cada consulta en una cadena con nombre."),
    ("app/raya/parametros_2026.py", "Los valores de ley de 2026 (salario mínimo, UMA, tarifa del ISR, cuotas del IMSS)."),
    ("app/raya/calculo.py", "El cálculo del recibo semanal. No toca la base: recibe números y regresa números."),
    ("app/raya/nomina.py", "El camino de la semana: abrir, calcular, reabrir, autorizar, pagar."),
    ("app/raya/incidencias.py", "Capturar, aprobar, rechazar y borrar incidencias."),
    ("app/raya/empleados.py", "Revisar un formulario, dar de alta/cambiar/baja, descuentos, CLABE y NSS."),
    ("app/raya/seguridad.py", "Contraseñas (Argon2id), bloqueo, recuperación y qué ve cada rol."),
    ("app/raya/documentos.py", "El PDF del recibo, el archivo del banco y los correos al buzón."),
    ("app/pantallas/estilo.py", "Colores, letras, botones y tablas que comparten todas las pantallas."),
    ("app/pantallas/ventana.py", "Inicio de sesión, barra lateral y el cambio entre pantallas."),
    ("app/pantallas/p_inicio.py", "Pantalla Inicio: en qué paso va la semana."),
    ("app/pantallas/p_empleados.py", "Pantalla Empleados, su formulario y la ventana de descuentos."),
    ("app/pantallas/p_incidencias.py", "Pantalla Incidencias."),
    ("app/pantallas/p_nomina.py", "Pantalla Nómina semanal y la ventana del recibo."),
    ("app/pantallas/p_recibos.py", "Pantalla Mis recibos (empleado)."),
    ("app/pantallas/p_consultas.py", "Pantalla Consultas (las consultas útiles)."),
]
SQL = [("bd/01_crear_base.sql", "Crea la base raya y el usuario raya_app."),
       ("bd/02_tablas.sql", "Las 11 tablas con sus reglas CHECK, índices y el verbo de cada relación."),
       ("bd/03_reglas.sql", "Los triggers: bitácora, camino de la semana, recibos congelados, incidencias."),
       ("bd/04_vistas_y_permisos.sql", "Las vistas y los permisos del usuario de la aplicación."),
       ("bd/05_catalogos.sql", "Los conceptos del recibo con su clave del SAT."),
       ("bd/06_datos_demo.sql", "La empresa de demostración (la genera herramientas/datos_demo.py)."),
       ("bd/07_consultas_utiles.sql", "Consultas listas para correr en pgAdmin o DataGrip.")]


def primera_linea(nodo):
    texto = ast.get_docstring(nodo) or ""
    return texto.strip().splitlines()[0] if texto.strip() else ""


def piezas_python(ruta):
    """(línea, nombre, qué es, para qué) de cada clase, función y consulta SQL del archivo."""
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    piezas = []
    for n in arbol.body:
        if isinstance(n, ast.ClassDef):
            piezas.append((n.lineno, n.name, "clase", primera_linea(n)))
            for m in n.body:
                if isinstance(m, ast.FunctionDef) and not m.name.startswith("__"):
                    piezas.append((m.lineno, f"{n.name}.{m.name}", "método", primera_linea(m)))
        elif isinstance(n, ast.FunctionDef):
            piezas.append((n.lineno, n.name, "función", primera_linea(n)))
        elif (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
              and n.targets[0].id.isupper() and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)
              and re.search(r"\b(SELECT|INSERT|UPDATE|DELETE)\b", n.value.value)):
            verbo = re.search(r"\b(SELECT|INSERT|UPDATE|DELETE)\b", n.value.value).group(1)
            tabla = re.search(r"\b(?:FROM|INTO|UPDATE)\s+(\w+)", n.value.value)
            piezas.append((n.lineno, n.targets[0].id, "SQL", f"{verbo} {tabla.group(1) if tabla else ''}".strip()))
    return piezas


def piezas_sql(ruta):
    piezas = []
    for i, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), start=1):
        m = re.match(r"^\s*CREATE\s+(?:UNIQUE\s+)?(TABLE|VIEW|FUNCTION|TRIGGER|INDEX)\s+(\w+)", linea, re.I)
        if m:
            piezas.append((i, m.group(2), m.group(1).lower(), ""))
    return piezas


def celda(texto):
    return texto.replace("|", "\\|")


def main():
    md = ["---", "titulo: Guía para leer el código de Raya",
          "subtitulo: Dónde está cada cosa, en qué archivo y en qué línea",
          "autor: Claude Opus 5.5 (Anthropic) para Leonardo Aguayo Lemus", "fecha: diciembre de 2026", "---", "",
          "# Cómo está armado", "",
          "## El mapa en una página", "",
          "**Raya son 3 capas que se leen de abajo hacia arriba:** la base de datos (carpeta `bd`), la lógica "
          "(carpeta `app/raya`, sin nada de pantallas) y las pantallas (carpeta `app/pantallas`). Una pantalla "
          "nunca escribe SQL: llama a una función de la lógica, y esa función usa una consulta con nombre de "
          "`consultas.py`.", "",
          "| Para saber... | Abra | Busque |", "|---|---|---|",
          "| qué SQL manda la app | app/raya/consultas.py | el nombre en mayúsculas (Ctrl+F) |",
          "| cómo se calcula un peso del recibo | app/raya/calculo.py | calcular_recibo, al final |",
          "| qué pasa al presionar un botón | la pantalla (p_*.py) | el texto del botón |",
          "| qué regla impone la base | bd/02_tablas.sql y bd/03_reglas.sql | CHECK o CREATE TRIGGER |",
          "| un valor de ley (UMA, ISR) | app/raya/parametros_2026.py | el nombre del valor |", "",
          "**Ejemplo de punta a punta (calcular la semana):** en `p_nomina.py` el botón «Calcular» llama a "
          "`nomina.calcular()`; esa función lee empleados con `EMPLEADOS_PARA_CALCULAR`, arma cada recibo con "
          "`calculo.calcular_recibo()` y lo guarda con `INSERTAR_RECIBO` e `INSERTAR_RENGLON`, todo dentro de una "
          "transacción. Si algo falla a la mitad, no se guarda nada.", ""]

    md += ["# La aplicación (Python)", ""]
    for archivo, para_que in ORDEN:
        ruta = RAIZ / archivo
        piezas = piezas_python(ruta)
        lineas = len(ruta.read_text(encoding="utf-8").splitlines())
        md += [f"## {archivo}", "", f"**{para_que}** ({lineas} líneas)", ""]
        if piezas:
            md += ["| Línea | Nombre | Qué es | Para qué |", "|---|---|---|---|"]
            md += [f"| {l} | `{celda(n)}` | {q} | {celda(p)} |" for l, n, q, p in piezas]
        md.append("")

    md += ["# La base de datos (SQL)", ""]
    for archivo, para_que in SQL:
        ruta = RAIZ / archivo
        if not ruta.exists():
            continue
        piezas = piezas_sql(ruta)
        md += [f"## {archivo}", "", f"**{para_que}**", ""]
        if piezas:
            md += ["| Línea | Nombre | Qué es |", "|---|---|---|"]
            md += [f"| {l} | `{n}` | {q} |" for l, n, q, _ in piezas]
        md.append("")

    (RAIZ / "escolar").mkdir(exist_ok=True)
    (RAIZ / "escolar" / "07_Guia_para_leer_el_codigo.md").write_text("\n".join(md), encoding="utf-8")

    sql = ["-- =============================================================================",
           "--  07_consultas_utiles.sql · Raya 2.0",
           "--  Preguntas frecuentes a la base. Son las mismas de la pantalla «Consultas» de la app",
           "--  (app/raya/consultas.py, CONSULTAS_UTILES). Solo leen: no cambian nada.",
           "--      psql -U postgres -d raya -f bd/07_consultas_utiles.sql",
           "-- =============================================================================", ""]
    for i, (titulo, para_que, texto) in enumerate(consultas.CONSULTAS_UTILES, start=1):
        sql += [f"-- {i}. {titulo}", f"--    {para_que}", texto.rstrip() + ";", ""]
    (RAIZ / "bd" / "07_consultas_utiles.sql").write_text("\n".join(sql), encoding="utf-8")
    print("escolar/07_Guia_para_leer_el_codigo.md y bd/07_consultas_utiles.sql")


if __name__ == "__main__":
    main()
