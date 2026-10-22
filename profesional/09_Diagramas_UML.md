---
title: "Catálogo de diagramas UML"
subtitle: "Raya · los 14 tipos de diagrama de UML 2.5, la navegación y las pantallas"
author: "Raya Software · Modelado: Claude Opus 5.5 (Anthropic)"
date: "22 de octubre de 2026 · Documento RS-NOM-09 · versión 1.0"
toc: true
---

# 1. Cómo está organizado

UML 2.5 define siete diagramas de **estructura** (qué hay) y siete de **comportamiento** (qué
pasa). Raya tiene al menos uno de cada tipo; cada diagrama está numerado (U01 a U14), se
entrega en PNG, SVG y PDF con su fuente editable (`.puml` de PlantUML o `.casos.json`), y se
revisó visualmente para que no tenga líneas cruzadas.

| Clave | Tipo | Familia | Qué responde |
|---|---|---|---|
| U01a–c | Clases | Estructura | ¿Qué conceptos existen y cómo se relacionan? |
| U02 | Objetos | Estructura | ¿Cómo se ve un caso real con valores? |
| U03 | Componentes | Estructura | ¿En qué piezas se divide el software? |
| U04 | Despliegue | Estructura | ¿En qué máquinas corre cada pieza? |
| U05 | Paquetes | Estructura | ¿Cómo se organizan las carpetas? |
| U06 | Estructura compuesta | Estructura | ¿Qué partes internas tiene un componente? |
| U07 | Perfil | Estructura | ¿Qué estereotipos propios usa el proyecto? |
| U08a–b | Casos de uso | Comportamiento | ¿Quién usa el sistema y para qué? |
| U09 | Actividad | Comportamiento | ¿Qué pasos sigue el cálculo de un recibo? |
| U10a–b | Máquina de estados | Comportamiento | ¿Por qué estados pasa cada cosa? |
| U11a–d | Secuencia | Interacción | ¿Qué mensajes se envían, en qué orden? |
| U12 | Comunicación | Interacción | ¿Quién habla con quién al timbrar? |
| U13 | Interacción general | Interacción | ¿Cómo se encadenan las secuencias en un periodo? |
| U14 | Tiempos | Interacción | ¿Cuándo cambia cada estado durante la semana? |

# 2. Estructura

![Figura U01a · Clases del dominio: organización y personal](../diagramas/uml/U01a_clases_organizacion_y_personal.png)

![Figura U01b · Clases del dominio: asistencia, nómina y comprobantes fiscales](../diagramas/uml/U01b_clases_nomina_y_fiscal.png)

![Figura U01c · Clases de la aplicación](../diagramas/uml/U01c_clases_aplicacion.png)

El diagrama de objetos usa un recibo real de la demostración: la nota comprueba que el neto
cuadra con percepciones y deducciones.

![Figura U02 · Objetos: un recibo real de la semana 42](../diagramas/uml/U02_objetos_recibo_real.png)

![Figura U03 · Componentes](../diagramas/uml/U03_componentes.png)

![Figura U04 · Despliegue](../diagramas/uml/U04_despliegue.png)

![Figura U05 · Paquetes](../diagramas/uml/U05_paquetes.png)

![Figura U06 · Estructura compuesta del timbrado](../diagramas/uml/U06_estructura_compuesta_entrega.png)

![Figura U07 · Perfil de estereotipos de Raya](../diagramas/uml/U07_perfil_raya.png)

# 3. Comportamiento

Los diagramas de casos de uso (U08a y U08b) están en el documento RS-NOM-04 junto con la
especificación de cada caso.

![Figura U09 · Actividad: cómo calcula el motor un recibo](../diagramas/uml/U09_actividad_calcular_recibo.png)

La máquina de estados del periodo (U10a) está impuesta en la base de datos por un disparador:
cualquier salto que no aparece en el diagrama se rechaza.

![Figura U10a · Estados del periodo](../diagramas/uml/U10a_estados_periodo.png)

![Figura U10b · Estados de incidencia, CFDI y empleado](../diagramas/uml/U10b_estados_incidencia_cfdi_empleado.png)

# 4. Interacción

![Figura U11a · Secuencia: iniciar sesión](../diagramas/uml/U11a_secuencia_iniciar_sesion.png)

![Figura U11b · Secuencia: calcular la prenómina](../diagramas/uml/U11b_secuencia_calcular_prenomina.png)

![Figura U11c · Secuencia: timbrar los recibos](../diagramas/uml/U11c_secuencia_timbrar.png)

![Figura U11d · Secuencia: dar de alta a un empleado](../diagramas/uml/U11d_secuencia_alta_empleado.png)

![Figura U12 · Comunicación: timbrar un recibo](../diagramas/uml/U12_comunicacion_timbrado.png)

![Figura U13 · Interacción general: un periodo de principio a fin](../diagramas/uml/U13_interaccion_general.png)

![Figura U14 · Tiempos: la semana 43](../diagramas/uml/U14_tiempos_semana_de_nomina.png)

# 5. Navegación y pantallas

![Figura N01 · Mapa de navegación por rol](../diagramas/pantallas/N01_mapa_de_navegacion.png)

Los bocetos (W) se dibujaron antes de programar las pantallas; las capturas reales están en el
manual de usuario (RS-NOM-07).

![Figura W01 · Bocetos: acceso, cambio de contraseña e inicio](../diagramas/pantallas/W01_acceso_e_inicio.png)

![Figura W02 · Bocetos: empleados](../diagramas/pantallas/W02_empleados.png)

![Figura W03 · Bocetos: incidencias, nómina y reportes](../diagramas/pantallas/W03_incidencias_nomina_reportes.png)
