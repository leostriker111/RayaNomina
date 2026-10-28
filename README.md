# Raya · Sistema de nómina

Sistema de nómina para México (proyecto de la asignatura Administración de Bases de Datos,
4NV40, UPIICSA-IPN). Calcula, autoriza, paga, timbra y entrega la nómina de **Teocintle
Panadería**, una empresa ficticia de Puebla con 40 trabajadores, conforme a la LFT, la LSS y
la LISR vigentes en 2026.

> Marcas y datos ficticios. Los CFDI que genera llevan la leyenda "SIN VALIDEZ FISCAL": el
> proveedor de timbrado es simulado.

## Qué hay aquí

| Carpeta | Contenido |
|---|---|
| `app/` | Aplicación en Python: `raya/` (servicios, motor de cálculo, CFDI) y `ventanas/` (interfaz) |
| `bd/` | Scripts de las bases `nomina` y `nomina_acceso`, en el orden en que se ejecutan |
| `pruebas/` | 73 pruebas automáticas (pytest) |
| `herramientas/` | Datos de prueba, demostración, diagramas, documentos, empaquetado |
| `diagramas/` | Proceso (P), UML (U), datos (R: el diagrama E-R completo y el simplificado), navegación (N), bocetos (W) y exposición (X): fuente editable, PNG, SVG y PDF |
| `profesional/` | Documentos para construir y operar (RS-NOM-00 a 09, anexo A1 y **documento maestro**) |
| `escolar/` | Explicaciones para aprender: fundamentos de nómina, guía para principiantes, explicación y guion de exposición, bitácora y fuentes oficiales |

## Instalar en otra computadora (sin clonar)

Para solo usar el programa no hace falta bajar el repositorio ni instalar Python:

1. Instale **PostgreSQL 16 o más reciente** con el usuario `postgres`. Es la única descarga
   pesada; si la computadora ya lo tiene, sáltese este paso.
2. Baje **un solo archivo**, `Raya-1.0.0-instalador.exe` (31 MB), de la sección *Releases*
   del repositorio (versión v1.0.0).
3. Ejecútelo. No pide permisos de administrador. En "Base de datos", marque **Crear las
   bases de datos ahora → Con la empresa de demostración**.
4. Abra Raya y entre con un usuario de `CONTRASENAS_DE_PRUEBA.md` (el instalador deja un
   acceso a ese archivo en el menú Inicio).

Una vez instalado funciona sin internet: el timbrado es simulado y los correos se guardan en
un buzón de pruebas local.

Con `gh` ya autenticado, la descarga es un solo comando:

```
gh release download v1.0.0 --repo leostriker111/RayaNomina --pattern "*.exe"
```

## Empezar (desde el código)

```
.\herramientas\reconstruir_demo.ps1      # bases con la demostración y dos periodos timbrados
correr.bat                               # abre la aplicación
python -m pytest pruebas -q              # pruebas
.\herramientas\empaquetar.ps1            # ejecutable e instalador
```

Usuarios y contraseñas de prueba: `CONTRASENAS_DE_PRUEBA.md`.

Requisitos: Windows 10/11, Python 3.12, PostgreSQL 16 o más reciente (usuario `postgres`).

## Documentación

Empiece por `profesional/RS-NOM_Documento_Maestro.pdf` (todo en un volumen con índice
general) o, para entender los conceptos, por `escolar/02_Guia_para_Principiantes.pdf`. Para
exponer el proyecto: `escolar/03_Explicacion_y_Guion_de_Exposicion.pdf`.

## Versiones

Ver `CHANGELOG.md`. Ramas: `main` (entregado), `develop` (integrado), `fase/*` (trabajo).

---
Análisis, diseño y construcción: Claude Opus 5.5 (Anthropic). Cliente: Leonardo Aguayo Lemus.
