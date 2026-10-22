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
| `diagramas/` | Proceso (P), UML (U), datos (R y C), navegación (N) y bocetos (W): fuente editable, PNG, SVG y PDF |
| `profesional/` | Documentos para construir y operar (RS-NOM-00 a 09, anexo A1 y **documento maestro**) |
| `escolar/` | Explicaciones para aprender: fundamentos de nómina, guía para principiantes, bitácora y fuentes oficiales |

## Empezar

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
general) o, para entender los conceptos, por `escolar/02_Guia_para_Principiantes.pdf`.

## Versiones

Ver `CHANGELOG.md`. Ramas: `main` (entregado), `develop` (integrado), `fase/*` (trabajo).

---
Análisis, diseño y construcción: Claude Opus 5.5 (Anthropic). Cliente: Leonardo Aguayo Lemus.
