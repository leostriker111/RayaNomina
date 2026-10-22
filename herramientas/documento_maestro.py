"""
Arma el DOCUMENTO MAESTRO: un solo volumen con todos los documentos profesionales, separados
por partes y con un índice general (entrevista, pregunta 58).

    python herramientas/documento_maestro.py      ->  profesional/RS-NOM_Documento_Maestro.md
    python ../../../Workbench/herramientas/md_word.py a-word profesional/RS-NOM_Documento_Maestro.md --pdf

Cada documento sigue existiendo por separado (es la versión que se edita); el maestro se
regenera uniendo las piezas, para que nunca haya dos versiones distintas del mismo texto:
  * el encabezado YAML de cada pieza se quita y su título pasa a ser un capítulo;
  * los títulos internos bajan dos niveles (# -> ###): parte, documento y sección;
  * las rutas de las imágenes no cambian: todas las piezas viven en la misma carpeta.
"""
import re
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PROFESIONAL = RAIZ / "profesional"
DESTINO = PROFESIONAL / "RS-NOM_Documento_Maestro.md"

PARTES = [
    ("Parte I · Requerimientos", ["00_Entrevista_Requerimientos.md", "01_SRS_Especificacion_de_Requerimientos.md"]),
    ("Parte II · Proceso de negocio", ["02a_Proceso_de_Nomina.md"]),
    ("Parte III · Modelo de datos", ["03_Modelo_de_Datos.md"]),
    ("Parte IV · Comportamiento del sistema", ["04_Casos_de_Uso.md", "09_Diagramas_UML.md"]),
    ("Parte V · Construcción y calidad", ["05_Arquitectura_y_Codigo.md", "06_Patrones_y_Flujos_Alternos.md",
                                          "08_Pruebas.md"]),
    ("Parte VI · Operación", ["07_Manual_de_Usuario.md"]),
    ("Parte VII · Identidad", ["02_Identidad_de_Marca.md"]),
    ("Anexos", ["anexos/A1_Diccionario_de_Datos.md"]),
]


def separar_encabezado(texto):
    """Regresa (diccionario del YAML, cuerpo). El YAML de estas piezas es simple: clave: "valor"."""
    datos = {}
    if texto.startswith("---"):
        _, yaml, cuerpo = texto.split("---", 2)
        for linea in yaml.strip().splitlines():
            if ":" in linea:
                clave, valor = linea.split(":", 1)
                datos[clave.strip()] = valor.strip().strip('"')
        return datos, cuerpo
    return datos, texto


def bajar_un_nivel(cuerpo):
    """# Título -> ## Título (fuera de los bloques de código, donde # no es un título)."""
    lineas, en_codigo = [], False
    for linea in cuerpo.splitlines():
        if linea.startswith("```"):
            en_codigo = not en_codigo
        if not en_codigo and re.match(r"#{1,5} ", linea):
            linea = "#" + linea
        lineas.append(linea)
    return "\n".join(lineas)


def ruta_de_imagenes(cuerpo, pieza):
    """Las piezas de anexos/ ven las imágenes desde una carpeta más abajo; se corrige la ruta."""
    if pieza.parent.name != "anexos":
        return cuerpo
    return cuerpo.replace("](../", "](").replace("](capturas/", "](capturas/")


def main():
    hoy = date.today()
    salida = ["---", 'title: "Raya · Sistema de nómina"',
              'subtitle: "Documento maestro del proyecto · requerimientos, proceso, datos, comportamiento, '
              'construcción y operación"',
              'author: "Raya Software · Análisis, diseño y construcción: Claude Opus 5.5 (Anthropic) · Cliente: '
              'Molinos y Hornos Teocintle, S.A. de C.V. (Dirección General: Leonardo Aguayo Lemus)"',
              f'date: "{hoy.day} de {MESES[hoy.month]} de {hoy.year} · Documento RS-NOM-00M · versión 1.0"',
              "toc: true", "---", "",
              "# Presentación", "",
              "Este volumen reúne, en un solo lugar y con un índice general, la documentación profesional del "
              "sistema de nómina Raya entregado a Molinos y Hornos Teocintle, S.A. de C.V. Cada parte corresponde a "
              "un documento que también se entrega por separado (clave RS-NOM-NN). Las figuras conservan la "
              "numeración de su familia: P proceso, U UML, R relacional, C conceptual, N navegación, W bocetos y "
              "M manual.", "",
              "| Parte | Contenido | Documentos |", "|---|---|---|"]
    for titulo, piezas in PARTES:
        salida.append(f"| {titulo} | {DESCRIPCION[titulo]} | {', '.join(clave_de(p) for p in piezas)} |")
    salida.append("")

    for titulo, piezas in PARTES:
        salida += ["", f"# {titulo}", ""]
        for nombre in piezas:
            pieza = PROFESIONAL / nombre
            datos, cuerpo = separar_encabezado(pieza.read_text(encoding="utf-8"))
            # Dos niveles abajo: la parte es "#", el documento "##" y sus secciones "###"
            cuerpo = bajar_un_nivel(bajar_un_nivel(cuerpo))
            cuerpo = ruta_de_imagenes(cuerpo, pieza)
            salida += ["", f"## {datos.get('title', nombre)}", "",
                       f"*{datos.get('date', '')}*", "", cuerpo.strip(), ""]
    DESTINO.write_text("\n".join(salida) + "\n", encoding="utf-8")
    print("Documento maestro:", DESTINO.relative_to(RAIZ))


def clave_de(nombre):
    if nombre.startswith("anexos/"):
        return "A1"
    return "RS-NOM-" + nombre.split("_")[0].upper()


MESES = {1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio", 7: "julio", 8: "agosto",
         9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"}
DESCRIPCION = {
    "Parte I · Requerimientos": "Entrevista aplicada y especificación de requerimientos",
    "Parte II · Proceso de negocio": "Cómo ocurre la nómina en la empresa",
    "Parte III · Modelo de datos": "Bases, entidades, cardinalidades, diagramas E-R y relacionales",
    "Parte IV · Comportamiento del sistema": "Casos de uso con flujos alternos y los 14 diagramas UML",
    "Parte V · Construcción y calidad": "Arquitectura, código, patrones y pruebas",
    "Parte VI · Operación": "Manual de usuario por rol",
    "Parte VII · Identidad": "Marca del producto y del cliente",
    "Anexos": "Diccionario de datos generado desde la base",
}


if __name__ == "__main__":
    main()
