---
title: "Arquitectura, código y método de trabajo"
subtitle: "Raya · Sistema de nómina"
author: "Raya Software · Diseño y construcción: Claude Opus 5.5 (Anthropic)"
date: "21 de octubre de 2026 · Documento RS-NOM-05 · versión 1.0"
toc: true
---

# 1. Vista general

Raya es una aplicación de escritorio para Windows escrita en Python 3.12, con interfaz
CustomTkinter, que trabaja contra dos bases PostgreSQL y un almacén de archivos en disco.

| Capa | Carpeta | Responsabilidad | No hace |
|---|---|---|---|
| Interfaz | `app/ventanas/` | Mostrar, capturar y avisar; esconde lo que el rol no puede | No calcula ni decide reglas |
| Servicios | `app/raya/` (empleados, incidencias, nomina, entrega, reportes, configuracion, checador) | Casos de uso: revisan permisos, validan, abren la transacción y llaman a la base | No dibujan |
| Motor de cálculo | `app/raya/calculo.py` | Reglas de la ley: percepciones, ISR, IMSS, deducciones | No toca base ni pantalla (es "puro") |
| Comprobante fiscal | `app/raya/cfdi.py`, `pac_simulado.py` | XML, cadena original, sello y timbre | No decide importes |
| Salidas | `recibo_pdf.py`, `correo.py`, `almacen.py` | PDF, correo y archivos | — |
| Datos | `bd/` | Esquema, reglas en la base, parámetros, datos de prueba | — |

![Figura U03 · Componentes](../diagramas/uml/U03_componentes.png)

![Figura U04 · Despliegue](../diagramas/uml/U04_despliegue.png)

![Figura U05 · Paquetes](../diagramas/uml/U05_paquetes.png)

# 2. Por qué esta arquitectura

| Decisión | Razón |
|---|---|
| **Motor de cálculo puro** | Recibe números y devuelve números. Se prueba con casos hechos a mano sin base ni pantalla; si la ley cambia, el cambio se hace en un solo lugar |
| **Cada servicio revisa el permiso** | Aunque una pantalla olvidara esconder un botón, la acción no se ejecuta (defensa en profundidad) |
| **Las reglas críticas también en la base** | Lo que no debe pasar nunca (neto negativo, reabrir un periodo cerrado, aprobar lo propio) lo rechaza PostgreSQL, sin importar el programa |
| **Transacciones de todo o nada** | El cálculo, el alta de empleado y el timbrado de cada recibo se confirman completos o no se confirman |
| **Simuladores con la misma interfaz que el servicio real** | El PAC y el correo de pruebas se sustituyen por los reales cambiando un solo módulo o una línea de `raya.ini` |
| **Configuración fuera del código** | `raya.ini` define conexión, almacén y correo; los valores de ley viven en tablas por año |

![Figura U01c · Clases de la aplicación](../diagramas/uml/U01c_clases_aplicacion.png)

![Figura U06 · Estructura compuesta del timbrado](../diagramas/uml/U06_estructura_compuesta_entrega.png)

# 3. Mapa del código

| Módulo | Líneas | Requerimientos | Pruebas |
|---|---|---|---|
| `raya/calculo.py` | 577 | RF-CAL-01..09, RF-CAL-12, RN-04..RN-32 | `test_calculo.py` (25) |
| `raya/nomina.py` | 442 | RF-CAL-01, RF-CAL-02, RF-CAL-12, RF-AUT-01..02, RF-REC-04, RNF-11 | `test_ciclo_nomina.py`, `test_permisos.py` |
| `raya/entrega.py` | 250 | RF-AUT-03, RF-CFD-01..05, RF-REC-01..03 | `test_ciclo_nomina.py` |
| `raya/cfdi.py` | 307 | RF-CFD-01..03, RF-EMP-03 | `test_cfdi.py` |
| `raya/pac_simulado.py` | 92 | RF-CFD-04, RF-CFD-05 | `test_cfdi.py` |
| `raya/empleados.py` | 250 | RF-EMPL-01..06, RF-PAG-01..03 | `test_datos_en_bd.py` |
| `raya/incidencias.py` | 94 | RF-INC-03, RF-INC-04 | `test_ciclo_nomina.py` |
| `raya/checador.py` | 322 | RF-INC-01, RF-INC-02, RF-INC-06 | `test_checador.py` (7) |
| `raya/configuracion.py` | 312 | RF-EMP-01..04, RF-USR-07 | `test_configuracion.py` (10) |
| `raya/acceso.py` | 181 | RF-USR-01..06 | `test_acceso.py` (4) |
| `raya/validaciones.py` | 109 | RF-EMPL-02, RF-PAG-02 | `test_validaciones.py` (5) |
| `raya/recibo_pdf.py` | 213 | RF-REC-01 | Inspección visual |
| `raya/correo.py` | 115 | RF-REC-02, RF-REC-05, RF-USR-06 | `test_acceso.py` |
| `raya/almacen.py` | 50 | RNF-08 | `test_ciclo_nomina.py` |
| `raya/reportes.py` | 72 | RF-REP-01, RF-REP-04 | `test_permisos.py` |
| `raya/ajustes.py` | 64 | RNF-12 (configuración) | — |
| `ventanas/*.py` | 1,392 | RNF-07 | Capturas de pantalla automatizadas |

# 4. Convenciones de código (código limpio)

Se siguieron las prácticas de *Clean Code* (Martin, 2008) adaptadas a un equipo
hispanohablante:

1. **Nombres que se leen.** En español y completos: `salario_base_de_cotizacion`,
   `dias_de_vacaciones`, `empleados_que_puedo_reportar`. Sin abreviaturas crípticas.
2. **El porqué antes del qué.** Cada función y módulo empieza con un comentario que explica
   la razón de la regla y su fundamento legal, no lo que el código ya dice.
3. **Explícito sobre ingenioso.** `if` y `for` claros aunque ocupen más renglones; nada de
   "una sola línea mágica" ni metaprogramación. El SQL se escribe completo en cada método.
4. **Funciones cortas y con un solo propósito.** El cálculo del recibo se divide en
   percepciones, horas extra, previsión social, ISR y subsidio, deducciones y costo patronal.
5. **Errores con mensaje para el usuario.** `ErrorDeNomina` y `ErrorDeAcceso` llevan el texto
   que se muestra en pantalla, con la regla que se violó.
6. **Dinero en `Decimal`**, redondeo a centavos mitad hacia arriba; nunca `float`.
7. **Refactorización continua.** Al final de cada iteración se revisó duplicidad y
   legibilidad; por ejemplo, la captura de la forma de pago se unificó en `_guardar_cuenta`
   para el alta y para el cambio.

# 5. Método de trabajo

## 5.1 Metodología híbrida

| Etapa | Método | Por qué |
|---|---|---|
| Requerimientos | Cascada: entrevista cerrada (RS-NOM-00) y SRS (RS-NOM-01) | Casi todo está escrito en la ley; conviene fijarlo de una vez |
| Construcción | Iteraciones cortas tipo Scrum, una por fase | Los valores de ley cambian cada año y el cliente ajusta al ver el sistema |
| Cada iteración | Prueba primero, código mínimo, refactorización, diagrama y bitácora | Calidad verificable en cada paso |

## 5.2 Control de versiones

| Elemento | Convención |
|---|---|
| Ramas | `main` (lo entregado), `develop` (lo integrado), `fase/NN-nombre` (cada fase) |
| Integración | Cada fase termina en una solicitud de integración (*pull request*) hacia `develop`, con descripción en `profesional/pull_requests/` |
| Versiones | SemVer `MAYOR.MENOR.PARCHE` (archivo `VERSION`); la entrega inicial es 1.0.0 |
| Mensajes de commit | *Conventional Commits*: `feat:`, `fix:`, `docs:`, `build:`, `test:` |
| Documentos | Cada versión anterior de un documento se mueve a `Workbench/trashcan` con sufijo `_vN` |
| Repositorio remoto | GitHub privado, publicado al cierre del proyecto |

## 5.3 Herramientas propias de apoyo

| Herramienta | Qué hace |
|---|---|
| `diagramas_desde_bd.py` | Dibuja el diagrama E-R de las dos bases (completo y simplificado) leyendo la base viva, y busca el acomodo con menos cruces |
| `diccionario_de_datos.py` | Genera el diccionario de datos desde la base y los scripts |
| `casos_de_uso_svg.py` | Dibuja los diagramas de casos de uso con acomodo fijo y revisión de cruces |
| `md_word.py` | Convierte los documentos de Markdown a Word y PDF con la plantilla corporativa |
| `capturar_pantallas.py` | Abre la aplicación y fotografía cada pantalla para el manual |
| `empaquetar.ps1` | Compila el ejecutable y el instalador |

# 6. Seguridad

| Amenaza | Control |
|---|---|
| Robo de contraseñas | Solo hash Argon2id; base de credenciales separada; la base rechaza texto plano |
| Adivinar contraseñas | Bloqueo de 15 minutos tras 5 intentos; mensajes que no revelan si el correo existe |
| Recuperación abusiva | Código de 6 dígitos de un solo uso, guardado como hash, vence en 15 minutos, 3 intentos |
| Abuso de privilegios | Permisos por rol revisados en cada servicio; separación de funciones también en la base |
| Ver datos ajenos | El empleado solo consulta lo ligado a su sesión; los costos solo para Finanzas y Dirección |
| Alteración de recibos | Huella SHA-256 de cada archivo; periodos cerrados inmodificables |
| Borrar el rastro | La aplicación no puede escribir ni borrar la bitácora |
| Inyección SQL | Todas las consultas con parámetros (`%s`), nunca con texto concatenado del usuario |
| Llave del CSD | Se guarda cifrada (como la entrega el SAT); su contraseña se pide al timbrar y no se guarda |
