"""
Arma el documento de Word de Raya 3.0:  raya3/documentos/Raya3_Correcciones.docx

    python raya3/documentos/hacer_documento.py

1. Lee raya3/bd/06_consultas.sql: cada consulta con su número, título y descripción.
2. Las corre sobre la base raya3 (con la demostración) y pega el RESULTADO como tabla.
3. Junta todo con el texto de este archivo en un Markdown (Raya3_Correcciones.md).
4. Pandoc lo pasa a Word con el mismo estilo de los documentos de la 2.0
   (escolar/01_Modelo_de_Datos.docx como plantilla). Los diagramas van en SVG para que
   no se pixelen al imprimir.
"""
import re
import subprocess
import zipfile
from decimal import Decimal
from pathlib import Path

import psycopg

AQUI = Path(__file__).resolve().parent
RAYA3 = AQUI.parent
PLANTILLA = RAYA3.parent / "escolar" / "01_Modelo_de_Datos.docx"
MD = AQUI / "Raya3_Correcciones.md"
DOCX = AQUI / "Raya3_Correcciones.docx"


def leer_consultas():
    """[(numero, titulo, descripcion, sql)] tal como están escritas en 06_consultas.sql."""
    texto = (RAYA3 / "bd" / "06_consultas.sql").read_text(encoding="utf-8")
    consultas = []
    for bloque in re.split(r"\n(?=-- \[\d+\])", texto)[1:]:
        lineas = bloque.strip().splitlines()
        numero, titulo = re.match(r"-- \[(\d+)\] (.+)", lineas[0]).groups()
        comentario = [l[3:] for l in lineas[1:] if l.startswith("-- ")]
        descripcion = " ".join(comentario).replace("Descripción: ", "")
        descripcion = descripcion[0].upper() + descripcion[1:]
        sql = "\n".join(l for l in lineas[1:] if not l.startswith("--")).strip()
        consultas.append((numero, titulo, descripcion, sql))
    return consultas


def como_texto(valor):
    if valor is None:
        return ""
    if isinstance(valor, Decimal):
        return f"{valor:,.2f}" if valor.as_tuple().exponent < 0 else str(valor)
    return str(valor).replace("|", "\\|")


def tabla_markdown(columnas, filas):
    if not filas:
        return "*La consulta no regresó filas: nadie gana fuera del tabulador de su puesto.*\n"
    # "numero_empleado" -> "numero empleado": así Word parte el encabezado en el espacio y no a media palabra
    texto = "| " + " | ".join(c.replace("_", " ") for c in columnas) + " |\n|" + "---|" * len(columnas) + "\n"
    for fila in filas:
        texto += "| " + " | ".join(como_texto(v) for v in fila) + " |\n"
    return texto


def seccion_de_consultas():
    texto = ""
    with psycopg.connect(host="localhost", dbname="raya3", user="postgres") as conexion:
        for numero, titulo, descripcion, sql in leer_consultas():
            cursor = conexion.execute(sql)
            columnas = [c.name for c in cursor.description]
            filas = cursor.fetchall()
            texto += (f"## {numero}. {titulo}\n\n**Descripción.** {descripcion}\n\n"
                      f"```sql\n{sql}\n```\n\n**Resultado** ({len(filas)} filas):\n\n"
                      + tabla_markdown(columnas, filas) + "\n")
    return texto


def contar(sql):
    with psycopg.connect(host="localhost", dbname="raya3", user="postgres") as conexion:
        return conexion.execute(sql).fetchone()[0]


TEXTO = """---
title: Raya 3.0
subtitle: Correcciones al modelo de datos y sistema simplificado
author: Equipo Raya · 4NV40 Administración de Bases de Datos · UPIICSA-IPN
date: diciembre de 2026
lang: es-MX
---

# Resumen

**Raya 3.0 atiende las observaciones del profesor sobre la versión 2.0.** El modelo pasa de 11 a {tablas} tablas porque ahora modela cosas que antes estaban forzadas: el historial de puestos, las prestaciones, los roles y permisos, y las entidades débiles. La aplicación, en cambio, se hizo **más chica**: un CRUD de dos tablas con filtros y la función de la nómina, con pantallas hechas en un diseñador que genera el código.

La versión 2.0 (con entrada de usuarios, recibos PDF, timbrado y todo lo demás) se queda tal cual como **versión plus**, en la etiqueta `v2.0.0` del repositorio.

| Observación | Qué se hizo | Dónde verlo |
|---|---|---|
| Atributos compuestos: nombre (con varios nombres y apellidos), domicilio, fechas | `nombre` = nombres + primer_apellido + segundo_apellido (opcional); `domicilio` en 7 partes; la fecha se queda como DATE | `bd/02_tablas.sql`, sección 2.1 |
| Relación directa área–puesto, con verbos en ambos sentidos | `puesto.id_area` (un área agrupa muchos puestos); el puesto de cada empleado es un **historial** con fecha de inicio y de fin (`ocupacion`) | secciones 2.2 y 2.7 |
| Separar el acceso del modelo; usuarios y permisos menos forzados | Esquema aparte `seguridad`: rol, permiso, rol_permiso, usuario y bitácora. Su único puente con la nómina es `usuario.id_empleado` | sección 2.6 |
| La incidencia es entidad débil del empleado | Llave primaria (id_empleado, fecha, tipo): no existe sin su empleado y se repite con otro empleado | sección 2.3 |
| "Recibo" cambia a "pago" | `recibo` → `pago` y `desglose` → `detalle_pago` (cada renglón del pago) | sección 2.4 |
| Bitácora relacionada con usuarios | `bitacora.id_usuario` es llave foránea a `usuario`: se sabe quién hizo cada cambio | sección 2.6 |
| Entidad de prestaciones | `prestacion` y `puesto_prestacion`: cada puesto otorga las suyas | sección 2.5 |
| App simple: CRUD de 2 tablas con filtros y la nómina, código hecho con herramienta | Pygubu Designer (Tkinter) genera `rayaui.py`; la lógica va en `raya.py` | capítulo 4 |
| SQL: al menos 2 tablas, descripción, consulta y resultado | 9 consultas, todas de varias tablas | capítulo 3, `bd/06_consultas.sql` |
| Un archivo que reconstruya la base y que guarde lo que hace la app | `05_datos_demo.sql` (INSERTs) + `cambios_app.sql` (la app agrega cada cambio) + botón de respaldo | capítulo 5 |

# El modelo de datos

## 2.1 Atributos compuestos

**Un atributo compuesto es uno que se divide en partes con significado propio.** En la 2.0 el nombre estaba en dos columnas (`nombre`, `apellidos`), así que "María de la Luz Guadalupe Hernández Pérez" no se podía ordenar por apellido, y alguien con un solo apellido quedaba con un hueco raro.

| Compuesto | Partes (columnas) | Reglas |
|---|---|---|
| **nombre** | `nombres` (uno o varios, VARCHAR 100), `primer_apellido`, `segundo_apellido` | El segundo apellido es **opcional** (NULL). Ninguna parte acepta números ni espacios en las orillas |
| **domicilio** | `calle`, `numero_exterior`, `numero_interior` (opcional), `colonia`, `codigo_postal` (5 dígitos), `municipio`, `entidad` | Así se puede filtrar por municipio o código postal |
| **fecha** | *no se parte* | El tipo DATE ya trae día, mes y año, y valida que no exista el 31 de febrero. Se saca la parte que haga falta con `EXTRACT(month FROM fecha)` o `age()` (consulta 7) |

**En brModelo** el compuesto se dibuja como un atributo pegado a la entidad, y de él (no de la entidad) cuelgan sus partes; el inspector lo marca solo como *Compuesto: Sí*. Al convertir a lógico, brModelo pregunta si lo manda a otra tabla o a columnas de la misma: se eligen **columnas**. Nuestra edición de brModelo además le pone NOT NULL a las partes que no son opcionales y respeta su orden.

## 2.2 Área, puesto y el historial de puestos

**Un área agrupa muchos puestos; cada puesto pertenece a una sola área.** Antes el área se sabía solo pasando por el empleado (`empleado.id_area`), y un puesto podía quedar "en dos áreas" por error. Ahora la relación es directa: `puesto.id_area`.

**Un puesto lo desempeñan muchos empleados a lo largo del tiempo**, con fecha de inicio y de fin. Eso es la tabla `ocupacion`: un renglón por cada puesto que tuvo un empleado. El puesto de hoy es el renglón sin fecha de fin (un índice único parcial impide que haya dos abiertos). Así se contesta "¿qué puesto tenía en tal semana?", y la nómina de una semana pasada toma el puesto de esa semana (consulta 4).

Cada relación tiene su verbo **en los dos sentidos**, guardado en la base como comentario de la llave foránea (`COMMENT ON CONSTRAINT`):

| Padre | → verbo → | Hija | ← verbo ← |
|---|---|---|---|
{verbos}

## 2.3 Entidades débiles: incidencia y ocupación

**Una entidad débil no tiene identificador propio: se identifica por su dueño más una llave parcial.** La incidencia no existe sin el empleado al que le pasó: "el empleado da las incidencias; las incidencias dependen del empleado". Por eso su llave primaria es **(id_empleado, fecha, tipo)**: el mismo día y el mismo tipo se pueden repetir, pero con otro empleado. Ya no tiene `id_incidencia`.

| Entidad débil | Dueño | Llave parcial | Llave primaria |
|---|---|---|---|
| `incidencia` | empleado | fecha, tipo | (id_empleado, fecha, tipo) |
| `ocupacion` | empleado | fecha_inicio | (id_empleado, fecha_inicio) |

**En brModelo** la línea entre la relación y la entidad débil se marca como *Entidad débil* en el inspector (se dibuja doble) y la llave parcial son sus atributos identificadores. El brModelo original no hacía nada distinto al convertir; **le agregamos** que, si la línea es doble, la llave foránea del dueño entre también en la llave primaria (`conversorConceitualParaLogico.java`, método `esLineaDebil`). El modelo conceptual de la sección 2.7 se convierte solo y da exactamente esas llaves.

## 2.4 Pago, detalle del pago y concepto

**El empleado no "cobra un recibo": recibe un pago.** El recibo es solo el papel que lo comprueba y se imprime a partir del pago. Por eso la tabla se llama `pago` (uno por empleado por semana) y sus renglones `detalle_pago`.

- **Concepto**: el catálogo de *tipos* de renglón que puede llevar un pago, cada uno con su clave del SAT: sueldo, horas extra, vales, ISR, IMSS, préstamo… Son 12 y no cambian con el uso.
- **Detalle del pago**: *este* concepto en *este* pago, con su importe, la parte exenta y la **explicación** de la cuenta ("450.00 diarios × 7 días = 3150.00"). Es una entidad asociativa entre pago y concepto: un pago tiene varios conceptos y un concepto aparece en muchos pagos (consulta 5).

## 2.5 Prestaciones

**Una prestación es lo que la empresa da además del sueldo** (vales de despensa, premio de asistencia, premio de puntualidad). Se calcula como monto fijo o como porcentaje del sueldo, y algunas se pierden con una falta. Cada puesto otorga las suyas (`puesto_prestacion`, muchos a muchos) y cada prestación sale en el pago con su concepto. Agregó dos tablas y ninguna regla rara: el cálculo solo recorre las prestaciones del puesto (consulta 3).

## 2.6 Seguridad aparte: usuarios, roles, permisos y bitácora

**Quién entra al sistema y qué puede hacer no es parte de la nómina**, así que vive en su propio esquema, `seguridad`. En la 2.0 el rol era un texto en el usuario y los permisos un diccionario en el código; ahora es el modelo de roles de siempre:

- `rol` (Dirección, RH, Nóminas, Supervisor) y `permiso` (ver empleados, editar puestos, generar la nómina…), unidos por `rol_permiso`.
- `usuario` tiene un rol. Su único puente con la nómina es `id_empleado`, opcional y único: un usuario *puede* ser también trabajador (el supervisor), pero el de Dirección no.
- `bitacora` ahora es hija de `usuario`: cada cambio dice **quién** lo hizo (consulta en la app), qué tabla, qué llave, y el registro antes y después en JSON. La llenan triggers, así que no se puede saltar. Si alguien entra directo a la base, queda el usuario de la base de datos.

La app se conecta con un usuario de base (`raya_app`) que **no puede leer** las contraseñas ni borrar en la bitácora.

## 2.7 Diagramas

**Diagrama entidad-relación completo** (todas las tablas, en pata de gallo). Lo dibuja `modelo/diagramas.py` leyendo la base, así que no se queda atrás del esquema.

![Diagrama E-R completo](../modelo/raya3_er_completo.svg){{width=100%}}

**Diagrama entidad-relación simplificado** (solo llaves, para ver las relaciones de un vistazo).

![Diagrama E-R simplificado](../modelo/raya3_er_simplificado.svg){{width=100%}}

**Modelo conceptual en brModelo** (notación de Heuser): atributos compuestos con sus partes colgando, líneas dobles en las entidades débiles y cada rombo con sus dos verbos. Lo genera `modelo/generar_conceptual.py`; brModelo lo convierte a lógico y saca el SQL (`modelo/raya3_postgresql.sql`).

![Modelo conceptual en brModelo](../modelo/raya3_conceptual.png){{width=100%}}

## 2.8 Las {tablas} tablas

| Tabla | Esquema | Qué guarda | Llave primaria |
|---|---|---|---|
| area | public | Departamentos: producción, mostrador, reparto, administración | id_area |
| puesto | public | Puestos con su tabulador (salario mínimo y máximo) y su área | id_puesto |
| prestacion | public | Lo que se da además del sueldo, fijo o en porcentaje | id_prestacion |
| puesto_prestacion | public | Qué prestaciones otorga cada puesto | (id_puesto, id_prestacion) |
| empleado | public | Trabajadores, con nombre y domicilio compuestos; nunca se borran | id_empleado |
| ocupacion | public | **Débil.** Historial de puestos con fecha de inicio y fin | (id_empleado, fecha_inicio) |
| incidencia | public | **Débil.** Faltas, incapacidades y horas extra por día | (id_empleado, fecha, tipo) |
| descuento | public | INFONAVIT, FONACOT o préstamo: cuánto por semana y entre qué fechas | id_descuento |
| periodo | public | Cada semana de nómina: calculada o pagada | id_periodo |
| pago | public | Lo que recibe un empleado en una semana (antes "recibo") | id_pago |
| detalle_pago | public | Cada renglón del pago: concepto, importe y explicación | (id_pago, clave_concepto) |
| concepto | public | Catálogo de percepciones y deducciones con clave del SAT | clave |
| rol | seguridad | Grupos de permisos | id_rol |
| permiso | seguridad | Acciones que se pueden permitir | clave |
| rol_permiso | seguridad | Qué permisos concede cada rol | (id_rol, clave_permiso) |
| usuario | seguridad | Quién entra, con su rol y, si aplica, su empleado | id_usuario |
| bitacora | seguridad | Quién cambió qué y cuándo, con el antes y el después | id_bitacora |

Las reglas de negocio que la base cuida sola (no se contrata a menores de 15 años, la transferencia necesita CLABE, el neto nunca es negativo, una semana pagada ya no se toca, etc.) están junto a cada columna en `bd/02_tablas.sql` y `bd/03_reglas_y_permisos.sql`, cada una con la ley o la razón que la pide.

# Consultas

Las {consultas} consultas están en `bd/06_consultas.sql`. Cada una usa al menos dos tablas; el resultado se tomó de la base con la empresa de demostración (40 empleados, semana 49 de 2026 pagada).

{seccion_consultas}

# El sistema

## 4.1 Qué hace

**La 3.0 hace tres cosas, y nada más**, en una sola ventana con tres pestañas:

1. **Empleados** (tabla 1 del CRUD): buscar por nombre o número y filtrar por área, puesto y estatus; alta, cambio y baja. Al cambiar de puesto no se sobrescribe: se cierra el renglón del historial y se abre uno nuevo. La baja es lógica: el empleado nunca se borra.
2. **Puestos** (tabla 2 del CRUD): filtrar por nombre y área; alta y cambio con su tabulador y las prestaciones que otorga.
3. **Nómina**: elegir la semana, **generar** los pagos de todos los empleados (con la explicación de cada renglón), revisarlos, sacar los **recibos en PDF** (el del empleado elegido o los de toda la semana, una hoja cada uno) y marcarla como pagada. Una semana pagada ya no se puede recalcular.

No hay pantalla de entrada ni manejo de usuarios: la app trabaja a nombre del usuario de RH y la bitácora lo registra.

## 4.2 Pantallas hechas con un diseñador

**Las pantallas no se programaron a mano: se dibujaron en Pygubu Designer**, un diseñador visual para Tkinter (la biblioteca de ventanas que ya trae Python). El diseño se guarda en `app/raya.ui` y el diseñador genera el código:

| Archivo | Quién lo escribe | Qué tiene |
|---|---|---|
| `raya.ui` | Pygubu Designer | El diseño: cada caja, botón, tabla y a qué función llama |
| `rayaui.py` | Pygubu Designer (botón *Generar código*) | La clase `RayaUI` con los widgets. Se vuelve a generar cada vez: no se edita |
| `raya.py` | Nosotros | Hereda de `RayaUI` y llena las funciones de los botones (`on_guardar_empleado`, `on_generar_nomina`…) |
| `datos.py` | Nosotros | Todo el SQL a la vista: cada INSERT, UPDATE y SELECT escrito completo |
| `nomina.py` | Nosotros | El cálculo del pago, sin base ni pantalla: recibe números y regresa números |
| `recibo_pdf.py` | Nosotros | El recibo en PDF (reportlab): solo dibuja lo que ya leyó `datos.py` |

Si se mueve un botón en el diseñador, se regenera `rayaui.py` y la lógica no se toca. Sin el diseñador abierto, `python app/generar_pantallas.py` hace lo mismo que su botón.

![Empleados: filtros, lista y formulario con nombre y domicilio compuestos](capturas/01_empleados.png){{width=100%}}

![Empleados filtrados por el área de Producción](capturas/02_empleados_filtro_produccion.png){{width=100%}}

![Puestos: área, tabulador y las prestaciones que otorga](capturas/03_puestos.png){{width=100%}}

![Nómina de la semana 49: cada pago y el detalle con su explicación](capturas/04_nomina_semana49.png){{width=100%}}

![El recibo PDF de un pago: percepciones, deducciones, neto y cómo se calculó cada renglón](capturas/05_recibo_pdf.png){{width=85%}}

# Reconstruir la base

**Si la base se borra, se vuelve a dejar igual con un comando.** Hay dos caminos y los dos se probaron automáticamente (la base se borra, se reconstruye y se compara tabla por tabla con una huella md5):

| Archivo | Qué es | Cómo se usa |
|---|---|---|
| `bd/01` a `bd/04` | La base vacía: tablas, reglas, permisos y catálogos | `crear_base.ps1` |
| `bd/05_datos_demo.sql` | La empresa de demostración en INSERTs | `crear_base.ps1 -Demo` |
| `bd/cambios_app.sql` | **Todo lo que se hace desde la app**, en orden. La app agrega cada operación como un bloque `BEGIN … COMMIT` con los valores ya puestos | `crear_base.ps1 -Demo -Cambios` |
| respaldo (botón *Respaldo .sql*) | Toda la información de la empresa como INSERTs, en el orden correcto | `crear_base.ps1 -Respaldo archivo.sql` |
| `bd/07_ajustar_secuencias.sql` | Deja los contadores de id después del último usado | lo corre `crear_base.ps1` solo |

Para que el archivo de cambios dé exactamente la misma base al volver a correrlo, la app pide el id a la secuencia **antes** de insertar y lo escribe en el INSERT. Si lo pusiera la base, un alta que falló gastaría un número y las llaves foráneas quedarían corridas.

# Pruebas

`pruebas/test_raya3.py` tiene {pruebas} pruebas automáticas y todas pasan (`python -m pytest raya3/pruebas`):

- **Cálculo** (sin base): semana completa, una falta (7 − 7/6 = 5.8333 días), horas extra dobles y triples, prestación que se pierde con una falta, cuota sindical, descuento que no deja el neto negativo.
- **Reglas de la base**: la incidencia no se repite el mismo día y tipo (pero sí con otro empleado), un nombre con números no entra, un solo puesto abierto por empleado, una semana pagada no se toca, la app no puede leer contraseñas, la bitácora registra quién y qué cambió.
- **CRUD y nómina**: alta con su historial, filtros, cambio de puesto que guarda la historia, puestos con prestaciones, tabulador al revés rechazado, nómina de la semana 50 con un empleado que entró a media semana, recálculo sin duplicar, marcar pagada y baja.
- **Reconstrucción**: con el archivo de cambios y con el respaldo la base queda idéntica.
"""


def verbos():
    with psycopg.connect(host="localhost", dbname="raya3", user="postgres") as conexion:
        filas = conexion.execute("""
            SELECT confrelid::regclass::text, conrelid::regclass::text, obj_description(oid, 'pg_constraint')
              FROM pg_constraint WHERE contype = 'f' ORDER BY 2, 1""").fetchall()
    texto = ""
    for padre, hija, comentario in filas:
        ida, _, regreso = (comentario or "").partition("|")
        texto += f"| {padre.split('.')[-1]} | {ida.strip()} | {hija.split('.')[-1]} | {regreso.strip()} |\n"
    return texto.rstrip("\n")


def contar_pruebas():
    texto = (RAYA3 / "pruebas" / "test_raya3.py").read_text(encoding="utf-8")
    return len(re.findall(r"^def test_", texto, re.MULTILINE))


def poner_png_de_respaldo(docx):
    """
    Pandoc mete los SVG sin la imagen PNG "de respaldo" que Word pone siempre (necesita
    rsvg-convert para hacerla). Sin ella, LibreOffice y algunos convertidores a PDF dejan el
    diagrama en blanco. Graphviz ya sacó el PNG junto a cada SVG: aquí se mete al .docx y se
    liga como imagen principal, con el SVG como extensión (igual que lo guarda Word).
    """
    with zipfile.ZipFile(docx) as z:
        archivos = {n: z.read(n) for n in z.namelist()}
    documento = archivos["word/document.xml"].decode("utf-8")
    relaciones = archivos["word/_rels/document.xml.rels"].decode("utf-8")
    tipos = archivos["[Content_Types].xml"].decode("utf-8")
    patron = re.compile(r'(<pic:cNvPr descr="([^"]+\.svg)"[^>]*/>.{0,300}?)<a:blip>', re.DOTALL)
    for n, m in enumerate(list(patron.finditer(documento)), start=1):
        png = (AQUI / m.group(2)).with_suffix(".png")
        archivos[f"word/media/respaldo{n}.png"] = png.read_bytes()
        relaciones = relaciones.replace("</Relationships>",
            f'<Relationship Id="rIdRespaldo{n}" Target="media/respaldo{n}.png" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"/></Relationships>')
        documento = documento.replace(m.group(0), m.group(1) + f'<a:blip r:embed="rIdRespaldo{n}">', 1)
        # pandoc declara el tipo de cada imagen una por una: sin esta línea Word dice "dañado"
        tipos = tipos.replace("</Types>", f'<Override PartName="/word/media/respaldo{n}.png" '
                                          'ContentType="image/png" /></Types>')
    archivos["[Content_Types].xml"] = tipos.encode("utf-8")
    archivos["word/document.xml"] = documento.encode("utf-8")
    archivos["word/_rels/document.xml.rels"] = relaciones.encode("utf-8")
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre, contenido in archivos.items():
            z.writestr(nombre, contenido)


def main():
    markdown = TEXTO.format(
        tablas=contar("SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('public', 'seguridad') "
                      "AND table_type = 'BASE TABLE'"),
        verbos=verbos(), consultas=len(leer_consultas()), seccion_consultas=seccion_de_consultas(),
        pruebas=contar_pruebas())
    MD.write_text(markdown, encoding="utf-8")
    subprocess.run(["pandoc", MD.name, "-o", DOCX.name, "--toc", "--toc-depth=2",
                    f"--reference-doc={PLANTILLA}", "--resource-path=.", "-f", "markdown+pipe_tables"],
                   cwd=AQUI, check=True, capture_output=True)
    poner_png_de_respaldo(DOCX)
    print(f"Listo: {DOCX}")


if __name__ == "__main__":
    main()
