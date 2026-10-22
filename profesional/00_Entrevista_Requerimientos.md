---
title: "Entrevista de levantamiento de requerimientos"
subtitle: "Proyecto Raya · Sistema de nómina para Molinos y Hornos Teocintle, S.A. de C.V."
author: "Entrevistador: Claude Opus 5.5 (Anthropic), analista de Raya Software · Entrevistado: Leonardo Aguayo Lemus, Director General del cliente"
date: "Aplicada el 21 de octubre de 2026 · Documento RS-NOM-00 · versión 2.0 (cerrada)"
toc: true
---

# 1. Ficha del instrumento

| Concepto | Detalle |
|---|---|
| Tipo de instrumento | Entrevista estructurada con propuesta por pregunta (*cuestionario de respuesta guiada*) |
| Objetivo | Definir el alcance funcional del sistema de nómina y las políticas laborales del cliente |
| Proveedor | Raya Software (equipo de análisis) |
| Cliente | Molinos y Hornos Teocintle, S.A. de C.V. (nombre comercial: Teocintle Panadería) |
| Entrevistador | Claude Opus 5.5 (Anthropic), analista de sistemas |
| Entrevistado | Leonardo Aguayo Lemus, Director General |
| Fecha de aplicación | 21 de octubre de 2026 |
| Modalidad | Cuestionario entregado por escrito y respondido por el cliente; las preguntas sin observación se consideran aceptadas en los términos propuestos |
| Número de reactivos | 58, en once bloques temáticos (A a K) |
| Estado | **Cerrada.** Con este documento concluye la toma de requerimientos; los cambios posteriores siguen el procedimiento de control de cambios (sección 5) |

**Método de registro.** Para cada reactivo se presentó una propuesta del analista basada en
la legislación vigente y en la práctica del sector. La columna *Respuesta del cliente*
transcribe la respuesta; cuando el cliente no hizo observación, se anota "Conforme". La
columna *Resolución* indica cómo queda el requerimiento y dónde se documenta.

# 2. Resumen ejecutivo

1. **Alcance confirmado.** Sistema de escritorio para el ciclo completo de nómina: alta de
   personal, incidencias, cálculo con apego a la ley 2026, autorización, dispersión bancaria,
   timbrado de CFDI 4.0 con complemento de nómina 1.2 (con proveedor de certificación
   simulado) y entrega del recibo.
2. **Cambios respecto de la propuesta original** (seis):
   - La empresa **sí cuenta con sindicato**: se incorpora la cuota sindical para el personal
     sindicalizado.
   - El registro de asistencia se hará con **un escáner de códigos QR que alimenta una hoja de
     Excel**; el sistema debe importar ese archivo.
   - La **forma de pago** la registra Recursos Humanos al contratar, a partir del formato que
     firma el trabajador; no se envía correo para elegirla.
   - Los correos podrán enviarse por un **servidor de correo real**, indicando siempre si el
     envío es real o de prueba.
   - Se agrega la **recuperación de contraseña por código enviado al correo**.
   - La documentación se presenta con **estilo ejecutivo**, diagramas numerados y un
     **documento maestro** con índice general.
3. **Prioridad del cliente.** Contar cuanto antes con la documentación y el modelo de la base
   de datos; el rigor formal debe servir a la comprensión del proceso.

# 3. Registro de respuestas

## A. Identidad del proveedor y del cliente

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 1 | Nombre del producto | **Raya**, por la "lista de raya" histórica; lema *"Lo justo, a tiempo"* | Sí | Aceptado. Identidad en RS-NOM-02 |
| 2 | Empresa cliente | Molinos y Hornos Teocintle, S.A. de C.V.; panificadora de Puebla con planta y tres sucursales | Está bien | Aceptado |
| 3 | Plantilla a simular | 40 trabajadores | 40, sin inconveniente; si el cómputo lo exige, 20 | Se conservan **40**: el cálculo completo toma menos de un segundo |
| 4 | Entidad federativa | Puebla (impuesto sobre nómina de 3 %) | Conforme | Aceptado (RN-32) |

## B. Contratación y personal

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 5 | Tipos de contrato | Las cuatro duraciones del art. 35 LFT (obra, tiempo determinado, temporada, indeterminado) y las modalidades de prueba y capacitación inicial | Conforme | Aceptado (RF-EMPL-06, RN-01 a RN-03) |
| 6 | Sindicato | No | **Sí hay sindicato.** Si la complejidad aumenta mucho, puede omitirse | Se incorpora: contrato marcado como sindicalizado y **cuota sindical** (art. 110-VI LFT) solo a ese personal (RF-PRE-04) |
| 7 | Periodicidad de pago | Mixta: semanal para producción y reparto, quincenal para administración | Conforme | Aceptado |
| 8 | Turnos | Diurno, nocturno y mixto | Conforme | Aceptado (art. 61 LFT) |
| 9 | Registro de asistencia | Reloj checador que exporta un archivo y confirmación del supervisor | **Hoja de Excel alimentada por un escáner de códigos QR**; verificar compatibilidad de formatos | Se incorpora: gafetes con código QR, importación de **.xlsx y .csv**, armado de jornadas (incluye turnos nocturnos) y propuesta automática de incidencias (RF-INC-01, RF-INC-02, RF-INC-06) |
| 10 | Alta de empleados | Recursos Humanos captura; datos mínimos obligatorios | Conforme | Aceptado (RF-EMPL-01) |
| 11 | Expediente digital | Archivos fuera de la base, con referencia y huella SHA-256 | Conforme | Aceptado (RNF-08) |

## C. Prestaciones

| # | Prestación | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 12 | Aguinaldo | 20 días (ley: 15) | Conforme | Aceptado |
| 13 | Vacaciones | Las de ley | Conforme | Aceptado (art. 76 LFT) |
| 14 | Prima vacacional | 30 % (ley: 25 %) | Conforme | Aceptado |
| 15 | Prima dominical | La de ley, 25 % | Conforme | Aceptado |
| 16 | Descanso obligatorio trabajado | Salario doble adicional | Conforme | Aceptado |
| 17 | Horas extra | Dobles hasta 9 h semanales (2026); excedente triple | Conforme | Aceptado (RN-14) |
| 18 | Participación de utilidades (PTU) | Incluir el cálculo | Conforme | Aceptado (RF-CAL-12) |
| 19 | Vales de despensa | $1,200 mensuales | Conforme | Aceptado |
| 20 | Fondo de ahorro | 5 % del trabajador y 5 % de la empresa | Conforme | Aceptado |
| 21 | Premios de puntualidad y asistencia | 10 % cada uno | Conforme | Aceptado |
| 22 | Seguro de gastos médicos mayores | Solo gerencias | Conforme | Aceptado como prestación por puesto |
| 23 | Comisiones | 2 % de las ventas de mostrador | Conforme | Aceptado |

## D. Incidencias

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 24 | Incidencias reportables | Faltas, retardos, horas extra, incapacidades, permisos, vacaciones, domingos y festivos trabajados, daños | Conforme | Aceptado (RF-INC-03) |
| 25 | Retardos | Tres retardos equivalen a una falta y anulan el premio de puntualidad | Conforme | Aceptado |
| 26 | Autorización | El supervisor captura y Recursos Humanos aprueba | Conforme | Aceptado (separación de funciones) |
| 27 | Cobro de daños | Solo con conformidad firmada y dentro del 30 % del excedente del salario mínimo | Conforme | Aceptado (art. 110-I LFT) |

## E. Descuentos

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 28 | Descuentos aplicables | ISR, IMSS, INFONAVIT, FONACOT, préstamos, pensión alimenticia, fondo de ahorro | Conforme; se agrega la cuota sindical (reactivo 6) | Aceptado (RN-15) |
| 29 | Préstamos de la empresa | Sin interés, hasta un mes de salario | Conforme | Aceptado |
| 30 | Insuficiencia del neto | Nunca neto negativo; se difieren los descuentos, nunca la pensión alimenticia | Conforme | Aceptado (RN-16) |

## F. Forma de pago

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 31 | Medio de pago | Transferencia al banco que elija el trabajador, o efectivo/cheque | Conforme | Aceptado (art. 101 LFT) |
| 32 | Elección del trabajador | Correo con formulario de elección | **No se envía correo.** El trabajador entrega su cuenta al contratarse y Recursos Humanos la registra; para cambiarla acude a Nóminas o entrega un formato nuevo | Modificado: la cuenta se captura en el alta con la evidencia del formato firmado (RF-PAG-01) |
| 33 | Dispersión bancaria | Un archivo por banco | Conforme | Aceptado (RF-AUT-03) |

## G. Recibo y timbrado

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 34 | Timbrado | Proveedor de certificación simulado con llave de pruebas | Conforme | Aceptado (RF-CFD-04) |
| 35 | Certificado de sello digital | Certificados de prueba con el formato del SAT | Conforme | Aceptado |
| 36 | Entrega al trabajador | Correo con PDF y XML | Conforme | Aceptado (RF-REC-02) |
| 37 | Envío de correos | Solo a un buzón de pruebas local | **Permitir conectar un correo real**, indicando si el envío es real o de prueba | Se incorpora el modo REAL por servidor SMTP configurable; cada correo y cada registro indican su modo (RF-REC-05) |
| 38 | Cancelación de recibos | Simulada, con motivo del catálogo del SAT | Conforme | Aceptado (RF-CFD-06) |

## H. Finanzas y fuentes de datos

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 39 | Origen de los datos | Excel de Recursos Humanos y reloj checador | Conforme | Aceptado (RF-EMPL-08) |
| 40 | Información para Finanzas | Costo total por periodo y centro de costo, exportable a Excel | Conforme | Aceptado (RF-REP-01, RF-REP-04) |
| 41 | Pólizas contables | Fuera del alcance | Conforme | Fuera del alcance de la versión 1.0 |
| 42 | Finiquito, liquidación y cálculo anual | Finiquito y liquidación | Conforme | Aceptado (RF-CAL-11) |

## I. Usuarios y permisos

| # | Rol | Facultades propuestas | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 43 | Proveedor | Registrar la empresa al instalar (el sistema inicia vacío) | Conforme | Aceptado (RF-EMP-01) |
| 44 | Dirección General | Consulta total; autoriza cada nómina | Conforme | Aceptado |
| 45 | Recursos Humanos | Empleados, contratos, prestaciones; aprobación de incidencias | Conforme | Aceptado |
| 46 | Nóminas | Cálculo, timbrado y entrega; sin facultad para cambiar salarios | Conforme | Aceptado |
| 47 | Supervisor | Incidencias de su área únicamente | Conforme | Aceptado |
| 48 | Finanzas | Reportes de costo, solo lectura | Conforme | Aceptado |
| 49 | Empleado | Consulta de sus recibos | Conforme | Aceptado |
| 50 | Contraseñas | Hash Argon2id; bloqueo tras cinco intentos | Conforme; **agregar recuperación por correo con código**; para la demostración, un archivo con las contraseñas de prueba | Se incorpora la recuperación con código de seis dígitos de un solo uso (RF-USR-06) y el anexo de contraseñas de prueba |

## J. Interfaz, entregables y método

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 51 | Referencia de diseño | SAP Fiori | Conforme | Aceptado (RNF-07) |
| 52 | Tipo de aplicación | Escritorio (Python y CustomTkinter) | Conforme; **compilar a ejecutable e instalador, con ícono propio** | Se entrega ejecutable e instalador para Windows (RNF-12) |
| 53 | CRUD obligatorio | Empleados | Conforme | Aceptado |
| 54 | Metodología | Híbrida: requerimientos en cascada y construcción en iteraciones semanales | Conforme | Aceptado |
| 55 | Repositorio | GitHub privado, publicado al final | Conforme | Aceptado |

## K. Preguntas abiertas

| # | Reactivo | Respuesta del cliente | Resolución |
|---|---|---|---|
| 56 | Aspectos del proceso no contemplados | Sin observaciones | — |
| 57 | Prioridades de entrega | Tener cuanto antes la documentación y las tablas de la base de datos; la documentación debe explicar el proceso para que el modelo se entienda; no se exige rigor formal ortodoxo | La documentación y el modelo de datos pasan al primer lugar del plan |
| 58 | Formato de entrega | Todo con aspecto profesional, estilo sobrio y lenguaje ejecutivo; la entrevista debe presentarse como instrumento aplicado; autoría del analista con su nombre completo; diagramas numerados; un documento maestro con índice general | Se adopta como norma de documentación (sección 4) |

# 4. Normas de documentación acordadas

| Norma | Aplicación |
|---|---|
| Estilo | Sobrio y ejecutivo; cada documento abre con su propósito y su resumen |
| Autoría | "Claude Opus 5.5 (Anthropic)" como analista; el cliente como revisor |
| Identificación | Cada documento lleva clave (RS-NOM-NN), versión y fecha |
| Diagramas | Numerados por familia (P proceso, U UML, R relacional, C conceptual, N navegación, W pantallas) y referenciados en el texto |
| Formatos | Cada documento en Word (editable), PDF; cada diagrama en PNG, SVG y PDF, con su fuente editable |
| Documento maestro | Un volumen único con índice general que reúne los documentos profesionales por secciones |
| Separación | Documentos profesionales (para construir y vender) separados de los escolares (para explicar y aprender) |

# 5. Control de cambios posteriores

A partir de esta fecha, cualquier cambio de alcance se solicita por escrito, se evalúa su
impacto en requerimientos, base de datos y calendario, y se registra en la bitácora del
proyecto con su versión. Los ajustes derivados de esta entrevista quedaron incorporados en
la especificación RS-NOM-01 versión 2.0.

**Conformidad.** El cliente revisó las resoluciones de este documento el 21 de octubre de
2026 y dio por concluida la toma de requerimientos.
