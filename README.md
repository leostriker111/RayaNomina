# Raya · Sistema de nómina semanal

Proyecto de la asignatura Administración de Bases de Datos (4NV40, UPIICSA-IPN). Lleva la
nómina semanal de **Teocintle Panadería**, una empresa ficticia de Puebla con 40 trabajadores:
captura de incidencias, cálculo conforme a la LFT, la LSS y la LISR de 2026, autorización,
pago, timbrado simulado y recibos en PDF.

La versión 2.0 es la versión simplificada: una base de **11 tablas** que se lee de un vistazo,
una aplicación en Python sencillo con todo el SQL como cadenas de texto, y **brModelo
modificado como herramienta CASE** (conversión E-R → relacional, SQL para 21 manejadores,
MongoDB, Python y un servidor MCP para Claude).

> Marcas y datos ficticios. El timbre es simulado (un UUID) y los correos se guardan en una
> carpeta local.

## Instalar en otra computadora

Requisitos: Windows 10/11 y **PostgreSQL 16 o más reciente** con el usuario `postgres`.

Con `gh` instalado y la sesión iniciada (`gh auth login`), un solo comando en PowerShell quita
la versión anterior (1.0 o 2.0), borra sus bases, baja el instalador de la última versión,
lo instala y crea la base `raya` con la demostración:

```powershell
iex ((gh api -H "Accept: application/vnd.github.raw" "repos/leostriker111/RayaNomina/contents/herramientas/reinstalar.ps1?ref=v2.0.0") -join "`n")
```

Sin `gh`: baje `Raya-2.0.0-instalador.exe` de *Releases* (versión v2.0.0), ejecútelo (no pide
permisos de administrador) y marque **Crear la base de datos raya ahora → Con la
demostración**.

El instalador trae Raya y **brModelo CASE** con su propio Java. Usuarios de prueba:
`CONTRASENAS_DE_PRUEBA.md` (también en el menú Inicio).

## Qué hay aquí

| Carpeta | Contenido |
|---|---|
| `bd/` | Base `raya`: `01` a `07`, en el orden en que se ejecutan (tablas, reglas, vistas y permisos, catálogos, demostración, consultas útiles); `08` trae un INSERT de ejemplo por tabla |
| `app/` | Aplicación: `raya/` (lógica y cálculo; todo el SQL en `consultas.py`) y `pantallas/` (interfaz CustomTkinter) |
| `pruebas/` | 32 pruebas automáticas: 18 del cálculo y 14 contra la base |
| `case/` | brModelo edición CASE (`brModelo/`), servidor MCP (`mcp/`), modelo conceptual y todo lo generado (`generado/`: 21 scripts SQL, MongoDB, Python, diccionario) |
| `diagramas/` | E-R conceptual y relacional en SVG y PDF vectorial |
| `escolar/` | Documentos de entrega: modelo de datos, sistema, guía de uso, diagramas, presentación y guía para leer el código |
| `profesional/` | Entrevista de requerimientos con el cliente |
| `herramientas/` | Crear la base, datos de demostración, diagramas, empaquetado e instalador, reinstalación |

## Empezar desde el código

Requisitos: Python 3.12 y PostgreSQL 16+. Para compilar brModelo: JDK 21.

```powershell
.\herramientas\crear_base.ps1 -Demo     # base raya con la demostración
.\correr.bat                            # abre la aplicación
python -m pytest pruebas -q             # pruebas
.\case\brModelo\compilar.ps1            # compila brModelo CASE
.\case\regenerar.ps1                    # rehace case\generado desde el modelo conceptual
.\herramientas\empaquetar.ps1           # ejecutable e instalador
```

## brModelo edición CASE

brModelo 3 (código abierto, Java) con las opciones de una herramienta CASE dentro de sus menús
de siempre:

- **Diagrama → Convertir a lógico (automático):** sin preguntas; cada conflicto (atributos
  multivaluados, especializaciones, relaciones N:M o con atributos) se resuelve y se explica.
- **Generar código → Script SQL (DDL) para…:** la lista de manejadores de SAP PowerDesigner
  (Oracle, SQL Server, Azure SQL, PostgreSQL, MySQL, MariaDB, SQLite, Db2 LUW y z/OS, SAP HANA,
  ASE y SQL Anywhere, Teradata, Informix, Firebird, Access, Redshift, Greenplum, Netezza, Hive
  y ANSI). Cada script abre con lo que hay que revisar. Probados en PostgreSQL 18, SQL Server
  2025, MariaDB 11.4 y SQLite 3.49.
- **Generar código → MongoDB, Python y diccionario de datos.**
- **Puerto de control** en `127.0.0.1:47800` y servidor MCP (`case/mcp/brmodelo_mcp.py`) para
  que Claude abra, convierta, revise y genere código.

## Versiones

Ver `CHANGELOG.md`. La 1.0 completa (nómina quincenal, aguinaldo, PTU, CFDI 4.0, checador)
sigue en la etiqueta `v1.0.0`.

---
Análisis, diseño y construcción: Claude Opus 5.5 (Anthropic). Cliente: Leonardo Aguayo Lemus.
