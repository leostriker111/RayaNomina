---
title: "La herramienta CASE: de E-R a SQL con brModelo"
subtitle: "El núcleo de Raya dibujado como modelo conceptual, convertido a lógico y a físico por la propia herramienta"
author: "Claude Opus 5.5 (Anthropic) · para Leonardo Aguayo Lemus · 4NV40 Administración de Bases de Datos, UPIICSA-IPN"
date: "28 de octubre de 2026 · Documento escolar E-05"
toc: true
---

# 1. Qué es y qué se va a hacer

**Una herramienta CASE** (*Computer-Aided Software Engineering*, ingeniería de software
asistida por computadora) es un programa que construye software a partir de modelos. En
bases de datos hace tres saltos que, a mano, son mecánicos y fáciles de equivocar:

| Modelo | Qué dice | Quién lo hace aquí |
|---|---|---|
| Conceptual (E-R) | Qué cosas existen y cómo se relacionan, sin pensar en tablas | Nosotros (`case/generar_conceptual.py`) |
| Lógico (relacional) | Las tablas, sus columnas y sus llaves foráneas | brModelo, con su convertidor |
| Físico (SQL) | El `CREATE TABLE` para un motor concreto | brModelo, con su generador |

**brModelo** es la herramienta CASE de la materia: gratuita, hecha en Brasil (por eso sus
menús están en portugués) y pensada para enseñar la notación de Heuser.

**Por qué solo el núcleo.** Se modelan 9 de las 34 tablas de `nomina`: área, empresa,
periodo, empleado, puesto, recibo, concepto, incidencia y tipo de incidencia. Es lo que se
explica en la exposición: quién trabaja dónde, en qué periodo cobra y cómo se desglosa su
recibo. Las 34 completas están en el diagrama E-R (figuras R1 y R2), que se dibuja leyendo la
base viva.

**Glosario mínimo de brModelo.**

| Portugués | Español |
|---|---|
| Arquivo · Abrir · Salvar | Archivo · Abrir · Guardar |
| Entidade · Relacionamento · Atributo | Entidad · Relación · Atributo |
| Converter | Convertir |
| Aceitar todas as sugestões a partir de agora | Aceptar todas las sugerencias desde ahora |
| Fechar | Cerrar |

# 2. Abrir el modelo conceptual

**Paso 1. Generar el archivo.** El modelo está escrito como código para que se revise y se
regenere igual cada vez:

```
python case\generar_conceptual.py
```

Deja `case\raya_conceptual.xml` (145 figuras: 9 entidades, 10 relaciones, sus atributos y
cardinalidades).

**Paso 2. Abrirlo.** brModelo está en el menú Inicio. En *Arquivo > Abrir* hay que cambiar
el tipo de archivo a **BrModelo(xml)**; con el tipo que trae por omisión el archivo no
aparece. Luego se escribe la ruta completa en *Nombre de archivo*.

![Abrir el XML en brModelo](demo/capturas/case_01_abrir_xml.png){width=100%}

**Paso 3. El modelo conceptual.** Con el zoom en 50 % se ve completo, sin cruces:

![Modelo conceptual del núcleo de Raya en brModelo](demo/capturas/case_02_conceptual.png){width=100%}

**Cómo se lee.**

- Los **rectángulos** son entidades y los **rombos**, relaciones con su verbo (*organiza*,
  *adscribe*, *cobra*...).
- El **círculo negro** marca el identificador (la futura llave primaria); los blancos son
  atributos comunes.
- Cada línea lleva un par **(mín,máx)** junto a la entidad. En la notación de Heuser el par
  dice con cuántas ocurrencias de *esa* entidad se asocia una de la otra. Ejemplo: AREA
  (1,1) —adscribe— (0,n) EMPLEADO se lee "cada empleado pertenece a exactamente un área; un
  área tiene de cero a muchos empleados".
- **desglosa** es muchos a muchos: un recibo lleva varios conceptos (sueldo, ISR, IMSS...) y
  un concepto sale en muchos recibos. Por eso tiene atributos propios (importe gravado,
  importe exento, cantidad): no son del recibo ni del concepto, sino de "este concepto en
  este recibo".

**Qué no tiene, a propósito.** Ninguna llave foránea: en el modelo conceptual no existen.
Decidir dónde van es justo lo que hace la conversión.

# 3. Convertir a modelo lógico

**Paso 4. El convertidor.** Con el diagrama seleccionado, en el inspector de la izquierda,
*Converter* y el botón de los tres puntos. Lo primero que pregunta es si sustituir los
caracteres especiales (ç, ã, é); se deja la opción recomendada.

![Inicio de la conversión](demo/capturas/case_03_inicio_conversion.png){width=75%}

**Paso 5. Las preguntas de 1:N.** Por cada relación uno a muchos pregunta qué hacer. La
opción recomendada es la correcta: **llevar la llave del lado "uno" a la tabla del lado
"muchos"** (aquí, la llave de EMPRESA a AREA). La otra opción, crear una tabla para la
relación, solo se justifica si la relación tuviera atributos propios. Con *Aceitar todas as
sugestões a partir de agora* contesta todas las demás igual.

![El convertidor pregunta cómo resolver organiza (1:N)](demo/capturas/case_04_pregunta_1_a_n.png){width=75%}

Las relaciones **N:M no se preguntan**: un muchos a muchos no cabe en ninguna de las dos
tablas, así que la única salida es una tabla intermedia.

**Paso 6. El modelo lógico.** brModelo abre una pestaña nueva, *Lógico_1*:

![Modelo lógico generado por brModelo](demo/capturas/case_05_logico.png){width=100%}

Lo que hizo el convertidor:

- Cada entidad es una tabla, con su identificador como llave primaria (llave negra).
- Cada 1:N dejó una **llave foránea** en el lado muchos (llave verde): `FK_EMPRESA_id_empresa`
  en AREA, `FK_AREA_id_area` y `FK_PUESTO_id_puesto` en EMPLEADO, y así.
- **desglosa** se volvió tabla, con las dos llaves foráneas (`fk_RECIBO_id_recibo`,
  `fk_CONCEPTO_clave`) y sus tres importes. En la base real de Raya esa tabla se llama
  `recibo_concepto`.

# 4. Generar el SQL y revisarlo

**Paso 7. Convertir a físico.** En el inspector del modelo lógico, *Converter p/ físico*.
brModelo muestra el SQL; con el ícono de guardar se dejó en
`case\raya_fisico_brmodelo.sql`. (El visor recorta la primera palabra resaltada y se lee
`CREAT TABLE`; en el archivo guardado dice `CREATE TABLE` completo.)

![SQL generado por brModelo](demo/capturas/case_06_sql_fisico.png){width=80%}

**Paso 8. Revisarlo antes de correrlo.** El SQL sí corre, pero una herramienta CASE
resuelve lo mecánico y no conoce las reglas del negocio. Estas son las diferencias contra la
base real (`bd/01_nomina_esquema.sql`):

| Lo que generó brModelo | Por qué no basta | Lo que tiene la base real |
|---|---|---|
| Ninguna columna `NOT NULL` | Un empleado podría quedar sin área, contra el (1,1) del modelo | `NOT NULL` en cada llave y dato obligatorio |
| 7 llaves con `ON DELETE CASCADE`, entre ellas RECIBO hacia EMPLEADO | Borrar a un trabajador borraría sus recibos, que la ley obliga a conservar 5 años (CFF art. 30) | Las bajas son lógicas y las llaves hacia empleado son `RESTRICT` |
| `desglosa` sin llave primaria y con `ON DELETE SET NULL` | Admite el mismo concepto dos veces en un recibo e importes sueltos, sin recibo | `recibo_concepto` con llave compuesta (`id_recibo`, `clave_concepto`) |
| Ni un `CHECK` ni un `UNIQUE` | Aceptaría un RFC repetido o un salario negativo | `UNIQUE (rfc)`, `CHECK (salario_diario > 0)` y muchos más |
| Nombres como `FK_EMPRESA_id_empresa` | Largos y distintos a los del resto del sistema | `id_empresa` |

Por eso el SQL de una herramienta CASE es un punto de partida, no el final. En el
laboratorio escolar el script definitivo se escribió sobre el de brModelo, agregando solo lo
necesario. El esquema de Raya se escribió a mano desde el diseño, y este ejercicio sirve
para compararlo con lo que la herramienta habría generado.

# 5. Dónde quedó cada archivo

| Archivo | Qué es |
|---|---|
| `case/generar_conceptual.py` | El modelo conceptual escrito como código |
| `case/raya_conceptual.xml` | Lo que abre brModelo (Arquivo > Abrir, tipo BrModelo(xml)) |
| `case/raya_fisico_brmodelo.sql` | El SQL tal como lo generó brModelo, sin retocar |
| `bd/01_nomina_esquema.sql` | El esquema real de Raya, con las diferencias de la sección 4 |
