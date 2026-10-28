---
title: "Raya · Sistema de nómina"
subtitle: "Documento maestro del proyecto · requerimientos, proceso, datos, comportamiento, construcción y operación"
author: "Raya Software · Análisis, diseño y construcción: Claude Opus 5.5 (Anthropic) · Cliente: Molinos y Hornos Teocintle, S.A. de C.V. (Dirección General: Leonardo Aguayo Lemus)"
date: "28 de octubre de 2026 · Documento RS-NOM-00M · versión 1.0"
toc: true
---

# Presentación

Este volumen reúne, en un solo lugar y con un índice general, la documentación profesional del sistema de nómina Raya entregado a Molinos y Hornos Teocintle, S.A. de C.V. Cada parte corresponde a un documento que también se entrega por separado (clave RS-NOM-NN). Las figuras conservan la numeración de su familia: P proceso, U UML, R relacional, C conceptual, N navegación, W bocetos y M manual.

| Parte | Contenido | Documentos |
|---|---|---|
| Parte I · Requerimientos | Entrevista aplicada y especificación de requerimientos | RS-NOM-00, RS-NOM-01 |
| Parte II · Proceso de negocio | Cómo ocurre la nómina en la empresa | RS-NOM-02A |
| Parte III · Modelo de datos | Bases, entidades, cardinalidades, diagramas E-R y relacionales | RS-NOM-03 |
| Parte IV · Comportamiento del sistema | Casos de uso con flujos alternos y los 14 diagramas UML | RS-NOM-04, RS-NOM-09 |
| Parte V · Construcción y calidad | Arquitectura, código, patrones y pruebas | RS-NOM-05, RS-NOM-06, RS-NOM-08 |
| Parte VI · Operación | Manual de usuario por rol | RS-NOM-07 |
| Parte VII · Identidad | Marca del producto y del cliente | RS-NOM-02 |
| Anexos | Diccionario de datos generado desde la base | A1 |


# Parte I · Requerimientos


## Entrevista de levantamiento de requerimientos

*Aplicada el 21 de octubre de 2026 · Documento RS-NOM-00 · versión 2.0 (cerrada)*

### 1. Ficha del instrumento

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

### 2. Resumen ejecutivo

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

### 3. Registro de respuestas

#### A. Identidad del proveedor y del cliente

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 1 | Nombre del producto | **Raya**, por la "lista de raya" histórica; lema *"Lo justo, a tiempo"* | Sí | Aceptado. Identidad en RS-NOM-02 |
| 2 | Empresa cliente | Molinos y Hornos Teocintle, S.A. de C.V.; panificadora de Puebla con planta y tres sucursales | Está bien | Aceptado |
| 3 | Plantilla a simular | 40 trabajadores | 40, sin inconveniente; si el cómputo lo exige, 20 | Se conservan **40**: el cálculo completo toma menos de un segundo |
| 4 | Entidad federativa | Puebla (impuesto sobre nómina de 3 %) | Conforme | Aceptado (RN-32) |

#### B. Contratación y personal

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 5 | Tipos de contrato | Las cuatro duraciones del art. 35 LFT (obra, tiempo determinado, temporada, indeterminado) y las modalidades de prueba y capacitación inicial | Conforme | Aceptado (RF-EMPL-06, RN-01 a RN-03) |
| 6 | Sindicato | No | **Sí hay sindicato.** Si la complejidad aumenta mucho, puede omitirse | Se incorpora: contrato marcado como sindicalizado y **cuota sindical** (art. 110-VI LFT) solo a ese personal (RF-PRE-04) |
| 7 | Periodicidad de pago | Mixta: semanal para producción y reparto, quincenal para administración | Conforme | Aceptado |
| 8 | Turnos | Diurno, nocturno y mixto | Conforme | Aceptado (art. 61 LFT) |
| 9 | Registro de asistencia | Reloj checador que exporta un archivo y confirmación del supervisor | **Hoja de Excel alimentada por un escáner de códigos QR**; verificar compatibilidad de formatos | Se incorpora: gafetes con código QR, importación de **.xlsx y .csv**, armado de jornadas (incluye turnos nocturnos) y propuesta automática de incidencias (RF-INC-01, RF-INC-02, RF-INC-06) |
| 10 | Alta de empleados | Recursos Humanos captura; datos mínimos obligatorios | Conforme | Aceptado (RF-EMPL-01) |
| 11 | Expediente digital | Archivos fuera de la base, con referencia y huella SHA-256 | Conforme | Aceptado (RNF-08) |

#### C. Prestaciones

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

#### D. Incidencias

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 24 | Incidencias reportables | Faltas, retardos, horas extra, incapacidades, permisos, vacaciones, domingos y festivos trabajados, daños | Conforme | Aceptado (RF-INC-03) |
| 25 | Retardos | Tres retardos equivalen a una falta y anulan el premio de puntualidad | Conforme | Aceptado |
| 26 | Autorización | El supervisor captura y Recursos Humanos aprueba | Conforme | Aceptado (separación de funciones) |
| 27 | Cobro de daños | Solo con conformidad firmada y dentro del 30 % del excedente del salario mínimo | Conforme | Aceptado (art. 110-I LFT) |

#### E. Descuentos

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 28 | Descuentos aplicables | ISR, IMSS, INFONAVIT, FONACOT, préstamos, pensión alimenticia, fondo de ahorro | Conforme; se agrega la cuota sindical (reactivo 6) | Aceptado (RN-15) |
| 29 | Préstamos de la empresa | Sin interés, hasta un mes de salario | Conforme | Aceptado |
| 30 | Insuficiencia del neto | Nunca neto negativo; se difieren los descuentos, nunca la pensión alimenticia | Conforme | Aceptado (RN-16) |

#### F. Forma de pago

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 31 | Medio de pago | Transferencia al banco que elija el trabajador, o efectivo/cheque | Conforme | Aceptado (art. 101 LFT) |
| 32 | Elección del trabajador | Correo con formulario de elección | **No se envía correo.** El trabajador entrega su cuenta al contratarse y Recursos Humanos la registra; para cambiarla acude a Nóminas o entrega un formato nuevo | Modificado: la cuenta se captura en el alta con la evidencia del formato firmado (RF-PAG-01) |
| 33 | Dispersión bancaria | Un archivo por banco | Conforme | Aceptado (RF-AUT-03) |

#### G. Recibo y timbrado

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 34 | Timbrado | Proveedor de certificación simulado con llave de pruebas | Conforme | Aceptado (RF-CFD-04) |
| 35 | Certificado de sello digital | Certificados de prueba con el formato del SAT | Conforme | Aceptado |
| 36 | Entrega al trabajador | Correo con PDF y XML | Conforme | Aceptado (RF-REC-02) |
| 37 | Envío de correos | Solo a un buzón de pruebas local | **Permitir conectar un correo real**, indicando si el envío es real o de prueba | Se incorpora el modo REAL por servidor SMTP configurable; cada correo y cada registro indican su modo (RF-REC-05) |
| 38 | Cancelación de recibos | Simulada, con motivo del catálogo del SAT | Conforme | Aceptado (RF-CFD-06) |

#### H. Finanzas y fuentes de datos

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 39 | Origen de los datos | Excel de Recursos Humanos y reloj checador | Conforme | Aceptado (RF-EMPL-08) |
| 40 | Información para Finanzas | Costo total por periodo y centro de costo, exportable a Excel | Conforme | Aceptado (RF-REP-01, RF-REP-04) |
| 41 | Pólizas contables | Fuera del alcance | Conforme | Fuera del alcance de la versión 1.0 |
| 42 | Finiquito, liquidación y cálculo anual | Finiquito y liquidación | Conforme | Aceptado (RF-CAL-11) |

#### I. Usuarios y permisos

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

#### J. Interfaz, entregables y método

| # | Reactivo | Propuesta presentada | Respuesta del cliente | Resolución |
|---|---|---|---|---|
| 51 | Referencia de diseño | SAP Fiori | Conforme | Aceptado (RNF-07) |
| 52 | Tipo de aplicación | Escritorio (Python y CustomTkinter) | Conforme; **compilar a ejecutable e instalador, con ícono propio** | Se entrega ejecutable e instalador para Windows (RNF-12) |
| 53 | CRUD obligatorio | Empleados | Conforme | Aceptado |
| 54 | Metodología | Híbrida: requerimientos en cascada y construcción en iteraciones semanales | Conforme | Aceptado |
| 55 | Repositorio | GitHub privado, publicado al final | Conforme | Aceptado |

#### K. Preguntas abiertas

| # | Reactivo | Respuesta del cliente | Resolución |
|---|---|---|---|
| 56 | Aspectos del proceso no contemplados | Sin observaciones | — |
| 57 | Prioridades de entrega | Tener cuanto antes la documentación y las tablas de la base de datos; la documentación debe explicar el proceso para que el modelo se entienda; no se exige rigor formal ortodoxo | La documentación y el modelo de datos pasan al primer lugar del plan |
| 58 | Formato de entrega | Todo con aspecto profesional, estilo sobrio y lenguaje ejecutivo; la entrevista debe presentarse como instrumento aplicado; autoría del analista con su nombre completo; diagramas numerados; un documento maestro con índice general | Se adopta como norma de documentación (sección 4) |

### 4. Normas de documentación acordadas

| Norma | Aplicación |
|---|---|
| Estilo | Sobrio y ejecutivo; cada documento abre con su propósito y su resumen |
| Autoría | "Claude Opus 5.5 (Anthropic)" como analista; el cliente como revisor |
| Identificación | Cada documento lleva clave (RS-NOM-NN), versión y fecha |
| Diagramas | Numerados por familia (P proceso, U UML, R relacional, C conceptual, N navegación, W pantallas) y referenciados en el texto |
| Formatos | Cada documento en Word (editable), PDF; cada diagrama en PNG, SVG y PDF, con su fuente editable |
| Documento maestro | Un volumen único con índice general que reúne los documentos profesionales por secciones |
| Separación | Documentos profesionales (para construir y vender) separados de los escolares (para explicar y aprender) |

### 5. Control de cambios posteriores

A partir de esta fecha, cualquier cambio de alcance se solicita por escrito, se evalúa su
impacto en requerimientos, base de datos y calendario, y se registra en la bitácora del
proyecto con su versión. Los ajustes derivados de esta entrevista quedaron incorporados en
la especificación RS-NOM-01 versión 2.0.

**Conformidad.** El cliente revisó las resoluciones de este documento el 21 de octubre de
2026 y dio por concluida la toma de requerimientos.


## Especificación de Requerimientos de Software (SRS)

*21 de octubre de 2026 · Documento RS-NOM-01 · versión 2.0 (cerrada con la entrevista RS-NOM-00)*

### 1. Introducción

#### 1.1 Propósito

Este documento define **qué debe hacer** Raya, el sistema de nómina que se entregará a
Molinos y Hornos Teocintle, S.A. de C.V. ("el Cliente"). Es el contrato técnico entre el
Cliente y Raya Software: lo que aquí no está, no se construye; lo que aquí está, se prueba.
Sigue la estructura de ISO/IEC/IEEE 29148:2018.

#### 1.2 Alcance

Raya calcula, autoriza, paga, timbra y entrega la nómina de trabajadores asalariados
(régimen 02 del SAT) en México, conforme a la LFT, LSS, LINFONAVIT y LISR vigentes en 2026,
y mantiene el expediente laboral y la bitácora de quién hizo qué.

**Fuera del alcance de la versión 1.0:** declaración anual de ISR del trabajador, pólizas
contables, conexión real con IDSE/SUA del IMSS, conexión real con un PAC y dispersión real
a bancos. Para cada uno se entrega un **simulador** con la misma interfaz, de modo que
sustituirlo por el servicio real solo cambie un módulo.

#### 1.3 Definiciones

| Término | Definición |
|---|---|
| CFDI | Comprobante Fiscal Digital por Internet, versión 4.0, con complemento de nómina 1.2 rev. E |
| CSD | Certificado de Sello Digital del SAT (archivos .cer y .key) con el que el patrón firma sus CFDI |
| PAC | Proveedor Autorizado de Certificación: valida y timbra el CFDI (agrega UUID y sello del SAT) |
| UMA | Unidad de Medida y Actualización; 2026: 117.31 diarios (desde el 1 de febrero) |
| SBC | Salario Base de Cotización al IMSS (salario diario integrado, con tope de 25 UMA) |
| SDI | Salario Diario Integrado: salario diario × factor de integración (aguinaldo y prima vacacional) |
| Periodo | Lapso de pago: semanal (7 días) o quincenal (15 días) |
| Incidencia | Hecho del periodo que cambia el pago: falta, retardo, hora extra, incapacidad, etc. |
| Prenómina | Cálculo de un periodo antes de autorizarse |
| Dispersión | Archivo que se entrega al banco para depositar los netos |
| ISN | Impuesto sobre nómina estatal (Puebla: 3 %) |

#### 1.4 Referencias

Las fuentes oficiales están en `escolar/fuentes_oficiales/`; la lista con formato APA está
en el documento escolar de fundamentos.

#### 1.5 Nomenclatura de este documento

| Prefijo | Significa | Ejemplo |
|---|---|---|
| RF-MOD-NN | Requerimiento funcional del módulo MOD | RF-CAL-03 |
| RN-NN | Regla de negocio (de dónde sale un número o una restricción) | RN-12 |
| RNF-NN | Requerimiento no funcional (calidad, seguridad, rendimiento) | RNF-04 |
| CU-NN | Caso de uso (documento 02) | CU-07 |

**Prioridad (MoSCoW):** **D** = Debe (sin esto no se entrega), **Db** = Debería, **P** = Podría.
**Verificación:** **Pr** = prueba automatizada, **In** = inspección, **De** = demostración.

### 2. Descripción general

#### 2.1 Perspectiva del producto

Aplicación de escritorio para Windows que trabaja contra dos bases PostgreSQL: `nomina`
(datos de la empresa) y `nomina_acceso` (usuarios y contraseñas). Los archivos (XML, PDF,
expedientes) se guardan en un **almacén de archivos** en disco; la base guarda la ruta y su
huella SHA-256.

#### 2.2 Usuarios

| Rol | Descripción | Frecuencia de uso |
|---|---|---|
| Proveedor (soporte Raya) | Registra la empresa cliente al instalar | Una vez |
| Director(a) general | Autoriza cada nómina; ve todo | Cada periodo |
| Recursos Humanos | Empleados, contratos, prestaciones; aprueba incidencias | Diario |
| Nóminas | Calcula, revisa, timbra y entrega | Cada periodo |
| Supervisor | Captura incidencias de su área | Diario |
| Finanzas / Contador | Consulta costos y reportes | Cada periodo |
| Empleado | Consulta sus recibos y elige forma de pago | Ocasional |

#### 2.3 Restricciones

- **R-01** El cálculo debe apegarse a la ley vigente; los valores que cambian (UMA, salario
  mínimo, tarifas, porcentajes) **no** pueden estar escritos en el código: viven en tablas
  de parámetros por año.
- **R-02** El CFDI debe validar contra los XSD oficiales del SAT (cfdv40, nomina12, TFD11).
- **R-03** Las contraseñas no se guardan; solo su hash Argon2id.
- **R-04** Lenguaje Python 3.12, PostgreSQL 18, interfaz CustomTkinter.

#### 2.4 Supuestos

- La empresa tributa en el régimen general de ley de personas morales (601).
- Un solo registro patronal; clase de riesgo II (panificación) con prima inicial.
- La empresa tiene sindicato; parte del personal operativo está sindicalizado.
- La entrevista RS-NOM-00 quedó cerrada el 21 de octubre de 2026; sus resoluciones están
  incorporadas en esta versión (cambios marcados con **[v2]**).

### 3. Requerimientos funcionales

#### 3.1 Empresa y configuración (EMP)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-EMP-01 | El sistema debe arrancar **vacío** y permitir solo al rol Proveedor registrar la empresa cliente: razón social, RFC, régimen fiscal, registro patronal, clase de riesgo y prima, estado, código postal del domicilio fiscal y zona salarial. | D | De |
| RF-EMP-02 | Debe validar el RFC de la empresa (12 caracteres, fecha válida y dígito verificador). | D | Pr |
| RF-EMP-03 | Debe recibir el CSD (.cer, .key y contraseña), comprobar que la llave abre con la contraseña, que corresponde al certificado, que el certificado está vigente y que es del RFC de la empresa. | D | Pr |
| RF-EMP-04 | Debe administrar áreas/centros de costo, puestos (con su clase de riesgo y salario de referencia) y turnos (diurno, nocturno, mixto, con horario). | D | De |
| RF-EMP-05 | Debe tener una tabla de **parámetros por año** (UMA, salarios mínimos, tarifa ISR, subsidio, cuotas IMSS, límites de jornada) que el Proveedor actualiza sin tocar código. | D | In |

#### 3.2 Usuarios y seguridad (USR)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-USR-01 | Inicio de sesión con correo y contraseña. | D | Pr |
| RF-USR-02 | Bloquear 15 minutos tras 5 intentos fallidos consecutivos; registrar cada intento. | D | Pr |
| RF-USR-03 | Cada usuario tiene un rol; cada rol, una lista de permisos (RN-40). Un supervisor queda ligado a una o más áreas y solo ve esas. | D | Pr |
| RF-USR-04 | Contraseña mínima de 10 caracteres con letras y números; cambio obligatorio en el primer acceso. | Db | Pr |
| RF-USR-05 | Toda alta, cambio o baja de datos sensibles (salario, cuenta bancaria, contrato) queda en una **bitácora de auditoría** con usuario, fecha, valor anterior y nuevo. | D | Pr |
| RF-USR-06 | **[v2]** Recuperación de contraseña: el usuario pide un código de 6 dígitos que llega a su correo, vence en 15 minutos, se invalida tras 3 intentos o al usarse y se guarda solo como hash. La respuesta es la misma exista o no el correo. | D | Pr |
| RF-USR-07 | **[v2]** El Proveedor y Dirección crean usuarios; el sistema genera una contraseña temporal que se muestra una sola vez y obliga a cambiarla. Ningún usuario se borra: se desactiva. | D | Pr |

#### 3.3 Empleados y contratos (EMPL) — CRUD obligatorio

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-EMPL-01 | **Alta** de empleado con datos obligatorios: nombre(s), primer apellido, RFC, CURP, NSS, fecha de nacimiento, sexo, correo, código postal, fecha de ingreso, área, puesto. Opcionales: segundo apellido, teléfono, domicilio completo, estado civil, contacto de emergencia. | D | Pr |
| RF-EMPL-02 | Validar RFC (13), CURP (18, con dígito verificador) y NSS (11, con dígito verificador por algoritmo de Luhn). | D | Pr |
| RF-EMPL-03 | **Consulta** con búsqueda por nombre, número de empleado, RFC o área, y filtro por estado (activo, en prueba, baja). | D | De |
| RF-EMPL-04 | **Cambio** de datos; los cambios de salario generan un nuevo registro de **historial salarial** con fecha de aplicación (no se sobrescribe). | D | Pr |
| RF-EMPL-05 | **Baja lógica**: el empleado nunca se borra; se registra fecha y motivo de baja (catálogo) y deja de entrar a los cálculos. El borrado físico solo procede si no tiene ningún recibo. | D | Pr |
| RF-EMPL-06 | Registrar el **contrato**: tipo (art. 35 LFT y c_TipoContrato), fechas de inicio y fin (obligatoria si es determinado o temporada), periodo de prueba o capacitación inicial (con sus límites, RN-03), salario diario, tipo de jornada, periodicidad de pago. | D | Pr |
| RF-EMPL-07 | Avisar con 15 días de anticipación los contratos determinados, de temporada, de prueba y de capacitación que están por terminar. | Db | De |
| RF-EMPL-08 | Importar empleados desde una plantilla de Excel, validando renglón por renglón y reportando errores sin cargar los renglones malos. | Db | Pr |
| RF-EMPL-09 | Adjuntar documentos al expediente (INE, comprobante de domicilio, contrato firmado…) que se guardan en el almacén de archivos (RNF-08). | Db | Pr |

#### 3.4 Forma de pago (PAG)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-PAG-01 | **[v2]** La forma de pago (transferencia con banco y CLABE, efectivo o cheque) se captura en el **alta** del empleado, tal como la eligió en el formato que firma al contratarse; para cambiarla, el trabajador entrega un formato nuevo y Recursos Humanos lo registra. No se envía correo. | D | Pr |
| RF-PAG-02 | Validar la CLABE (18 dígitos, dígito de control) y que los 3 primeros dígitos correspondan al banco elegido (catálogo c_Banco). | D | Pr |
| RF-PAG-03 | Guardar la **evidencia del consentimiento** (fecha, medio, texto aceptado) conforme al art. 101 LFT. | D | In |

#### 3.5 Prestaciones (PRE)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-PRE-01 | Las prestaciones de ley (aguinaldo, vacaciones, prima vacacional, prima dominical, descanso obligatorio) vienen activadas y **no pueden quedar por debajo del mínimo legal**. | D | Pr |
| RF-PRE-02 | Permitir prestaciones **superiores** por política (todos), por puesto o por empleado: más días de aguinaldo, mayor % de prima vacacional, vales de despensa, fondo de ahorro, premios de puntualidad y asistencia, seguro de gastos médicos, comisiones. | D | Pr |
| RF-PRE-03 | Cada prestación tiene su clave SAT de percepción y su tratamiento: cuánto exenta de ISR y cuánto integra al SBC (RN-20 a RN-27). | D | Pr |
| RF-PRE-04 | **[v2]** Sindicato: el contrato indica si el trabajador es sindicalizado; a ellos, y solo a ellos, se les descuenta la cuota sindical ordinaria (% del sueldo fijado en la política, RN-17). | D | Pr |

#### 3.6 Asistencia e incidencias (INC)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-INC-01 | **[v2]** Importar el registro de asistencia en **Excel (.xlsx) o CSV**, en dos formatos: lecturas de un **escáner QR** (`fecha_hora, codigo`) o jornadas de reloj checador (`numero_empleado, fecha, entrada, salida`); armar entradas y salidas (incluidos turnos que cruzan la medianoche) y guardarlas como **registro electrónico de jornada** (art. 132-XXXIV LFT), conservando el archivo original como evidencia. | D | Pr |
| RF-INC-02 | Derivar automáticamente faltas, retardos y horas extra del registro, para que el supervisor las confirme. | Db | Pr |
| RF-INC-03 | El supervisor captura incidencias de su área: falta, retardo, horas extra, incapacidad (con folio del IMSS y tipo), permiso con y sin goce, vacaciones, domingo trabajado, festivo trabajado, **daño o avería** (con descripción y monto). | D | Pr |
| RF-INC-04 | RH aprueba o rechaza cada incidencia con comentario; solo las aprobadas afectan el cálculo. | D | Pr |
| RF-INC-05 | Rechazar horas extra que excedan los límites semanales del año (RN-14) y avisar. | D | Pr |
| RF-INC-06 | **[v2]** Imprimir gafetes con código QR (`RAYA-<número de empleado>`) y exportar el registro de jornada a Excel para entregarlo a la autoridad laboral. | D | De |

#### 3.7 Cálculo (CAL)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-CAL-01 | Abrir un periodo (tipo, fechas, fecha de pago) y calcular la **prenómina** de todos los empleados activos de esa periodicidad. | D | Pr |
| RF-CAL-02 | Calcular percepciones: sueldo de los días pagados, horas extra dobles y triples, prima dominical, festivo trabajado, premios, comisiones, vales, y en su periodo: aguinaldo, prima vacacional y PTU. | D | Pr |
| RF-CAL-03 | Separar cada percepción en **exenta** y **gravada** de ISR (RN-20 a RN-25). | D | Pr |
| RF-CAL-04 | Calcular el **SDI/SBC** con factor de integración y topes (RN-30). | D | Pr |
| RF-CAL-05 | Calcular las cuotas IMSS **obreras** (deducción) y **patronales** (costo) por ramo (RN-31). | D | Pr |
| RF-CAL-06 | Calcular el **ISR** con la tarifa del periodo y el **subsidio para el empleo** (RN-10 a RN-12). | D | Pr |
| RF-CAL-07 | Aplicar deducciones en el orden de prelación (RN-15): ISR, IMSS, pensión alimenticia, INFONAVIT, FONACOT, préstamo de la empresa, daños, fondo de ahorro, otros. | D | Pr |
| RF-CAL-08 | **Nunca** producir neto negativo: si no alcanza, diferir los descuentos de menor prelación y reportarlo (RN-16). | D | Pr |
| RF-CAL-09 | Mostrar el desglose de cada concepto con su fórmula y la regla que lo sustenta (trazabilidad del cálculo). | D | De |
| RF-CAL-10 | Comparar contra el periodo anterior y marcar variaciones mayores a 20 % en neto. | Db | Pr |
| RF-CAL-11 | Calcular **finiquito** (partes proporcionales, vacaciones pendientes, prima de antigüedad cuando proceda) y **liquidación** (más 3 meses y 20 días por año, según causa). | Db | Pr |
| RF-CAL-12 | Calcular la **PTU** de cada trabajador con el monto a repartir y el tope de 3 meses o promedio de 3 años (art. 127 LFT). | P | Pr |

#### 3.8 Autorización y pago (AUT)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-AUT-01 | Nóminas envía la prenómina a autorización con un resumen: número de empleados, total de percepciones, deducciones, neto y costo patronal. | D | De |
| RF-AUT-02 | El Director autoriza o rechaza con motivo; una nómina autorizada ya no se puede recalcular. | D | Pr |
| RF-AUT-03 | Generar el **archivo de dispersión** por banco (layout de texto con cuenta, nombre, importe y referencia) y un listado para pagos en efectivo. | D | Pr |

#### 3.9 CFDI y timbrado (CFD)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-CFD-01 | Generar por empleado el CFDI 4.0 tipo "N" con complemento de nómina 1.2: emisor, receptor, percepciones, deducciones, otros pagos (subsidio), incapacidades y horas extra. | D | Pr |
| RF-CFD-02 | Calcular la **cadena original** con las XSLT oficiales del SAT y **sellarla** con la llave del CSD (RSA-SHA256), incluyendo número de certificado y certificado en Base64. | D | Pr |
| RF-CFD-03 | Validar el XML contra los XSD oficiales antes de enviarlo. | D | Pr |
| RF-CFD-04 | Enviar al **PAC simulado**, que valida estructura y sello, asigna UUID y fecha de timbrado, sella con su propia llave y devuelve el Timbre Fiscal Digital 1.1. | D | Pr |
| RF-CFD-05 | Si el PAC rechaza, guardar el código y mensaje de error y permitir corregir y reintentar sin duplicar folios. | D | Pr |
| RF-CFD-06 | Cancelar un CFDI timbrado con motivo del catálogo del SAT (01 a 04) y, si aplica, el UUID que lo sustituye. | Db | Pr |

#### 3.10 Recibo, correo y archivo (REC)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-REC-01 | Generar el recibo en **PDF** con la identidad de la empresa: datos del patrón y trabajador, periodo, percepciones, deducciones, neto en número y letra, UUID, sellos y código QR de verificación. | D | De |
| RF-REC-02 | Enviar a cada trabajador un **correo con formato** (asunto, saludo, resumen del periodo y neto) y los adjuntos PDF y XML. | D | De |
| RF-REC-03 | Guardar XML y PDF en el almacén de archivos (RNF-08) y en la base solo su ruta, tamaño y SHA-256. | D | Pr |
| RF-REC-04 | El empleado puede consultar y descargar sus recibos de los últimos 5 años. | Db | De |
| RF-REC-05 | **[v2]** Los correos se envían en modo **PRUEBA** (buzón local) o **REAL** (servidor SMTP configurado en `raya.ini`, con opción de redirigir todo a una bandeja de revisión). Cada correo indica en su pie si es real o simulado y cada registro guarda su modo y a quién llegó. | D | Pr |

#### 3.11 Reportes (REP)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-REP-01 | Costo total del periodo por centro de costo: percepciones, cuotas patronales IMSS por ramo, INFONAVIT 5 %, ISN 3 %. | D | Pr |
| RF-REP-02 | Acumulados por empleado en el año (base para el cálculo anual y constancias). | Db | Pr |
| RF-REP-03 | ISR retenido del mes por enterar al SAT y cuotas IMSS por pagar. | Db | Pr |
| RF-REP-04 | Exportar cualquier reporte a Excel. | Db | De |

### 4. Reglas de negocio (con su fundamento)

Los valores numéricos de 2026 se toman de la tabla de parámetros (RF-EMP-05).

| ID | Regla | Fundamento |
|---|---|---|
| RN-01 | Toda relación de trabajo es por obra determinada, tiempo determinado, temporada o tiempo indeterminado; a falta de estipulación, es por tiempo indeterminado. | Art. 35 LFT |
| RN-02 | El contrato por tiempo determinado solo procede si lo exige la naturaleza del trabajo, para sustituir temporalmente a otro trabajador, o en los casos de ley. | Art. 37 LFT |
| RN-03 | Periodo de prueba: solo en contratos indeterminados o de más de 180 días; máximo 30 días (180 para dirección o técnicos especializados). Capacitación inicial: máximo 3 meses (6 para dirección). No se pueden encadenar. | Arts. 39-A, 39-B, 39-D LFT |
| RN-04 | Salario diario ≥ salario mínimo de la zona (2026: 315.04 general; 440.87 frontera norte). | Art. 90 LFT; resolución CONASAMI |
| RN-05 | Aguinaldo ≥ 15 días de salario, antes del 20 de diciembre; proporcional si no completó el año. | Art. 87 LFT |
| RN-06 | Vacaciones: 12 días al cumplir el 1.er año, +2 por año hasta 20 (5.º año); desde el 6.º, +2 por cada 5 años. | Art. 76 LFT |
| RN-07 | Prima vacacional ≥ 25 % del salario de los días de vacaciones. | Art. 80 LFT |
| RN-08 | Prima dominical ≥ 25 % del salario diario por domingo trabajado. | Art. 71 LFT |
| RN-09 | Descanso obligatorio trabajado: salario doble además del salario del día. Días: 1 ene, 1.er lunes de feb, 3.er lunes de mar, 1 may, 16 sep, 3.er lunes de nov, 1 oct sexenal, 25 dic y jornada electoral. | Arts. 74, 75 LFT |
| RN-10 | ISR del periodo = tarifa del art. 96 ajustada al periodo (Anexo 8 RMF 2026) aplicada a la suma de percepciones gravadas. | Art. 96 LISR; Anexo 8 RMF 2026 |
| RN-11 | Subsidio para el empleo 2026: 15.02 % de la UMA mensual (535.65 al mes) si el ingreso gravado mensual no excede 11,492.66; se proporciona al periodo; se resta del ISR y nunca se entrega en efectivo el excedente. | Decreto DOF 31-12-2025 |
| RN-12 | No se retiene ISR a quien solo percibe el salario mínimo. | Art. 96 LISR, 1er párrafo |
| RN-13 | Jornada máxima semanal: 48 h en 2026 (46 en 2027 … 40 en 2030). Diaria: 8 diurna, 7 nocturna, 7.5 mixta. | Arts. 59, 61 LFT y 2.º transitorio DOF 01-05-2026 |
| RN-14 | Horas extra: se pagan al **doble** hasta el límite semanal del año (9 h en 2026 y 2027, 10, 11, 12 hasta 2030), en máximo 4 h diarias y 4 días; las que lo excedan, hasta 4 más por semana, al **triple**. Jornada total ≤ 12 h diarias. | Arts. 66, 68 LFT; 4.º transitorio DOF 01-05-2026 |
| RN-15 | Orden de prelación de deducciones: ISR, cuotas IMSS, pensión alimenticia, INFONAVIT, FONACOT, préstamos de la empresa, daños, fondo/caja de ahorro, otros. | Arts. 97, 110 LFT (práctica de prelación) |
| RN-16 | Descuentos del art. 110 fr. I y IV: máximo 30 % del excedente del salario mínimo; préstamo máximo un mes de salario. FONACOT: máximo 20 % del salario. La pensión alimenticia no tiene ese tope y nunca se difiere. | Arts. 97, 110 LFT |
| RN-17 | **[v2]** Cuota sindical ordinaria: se descuenta solo al trabajador sindicalizado, en el porcentaje fijado por los estatutos del sindicato; va después de FONACOT en la prelación y se difiere si no alcanza el neto. | Art. 110-VI LFT; c_TipoDeduccion 019 |
| RN-20 | Horas extra: exentas de ISR al 100 % para quien gana el mínimo; para los demás, 50 % exento sin exceder 5 UMA por semana. | Art. 93-I LISR |
| RN-21 | Aguinaldo exento hasta 30 UMA al año. | Art. 93-XIV LISR |
| RN-22 | Prima vacacional y PTU exentas hasta 15 UMA al año cada una. | Art. 93-XIV LISR |
| RN-23 | Prima dominical exenta hasta 1 UMA por domingo trabajado. | Art. 93-XIV LISR |
| RN-24 | Previsión social (vales, fondo de ahorro): exenta, pero si la suma de sueldos más previsión social del año excede 7 UMA anuales, la previsión social exenta se limita a 1 UMA anual; el resto es gravado. | Art. 93, penúltimo párrafo LISR |
| RN-25 | Prima de antigüedad, indemnizaciones y pagos por separación: exentos hasta 90 UMA por año de servicio. | Art. 93-XIII LISR |
| RN-26 | **[v2]** PTU: el 10 % de la renta gravable se reparte en dos mitades, una por días trabajados y otra por salarios devengados en el ejercicio; tope de tres meses de salario por trabajador; no participan directores ni gerentes generales, ni eventuales con menos de 60 días. Se paga a más tardar en mayo. | Arts. 117, 122, 123, 127 LFT |
| RN-27 | **[v2]** Pagos extraordinarios (aguinaldo, PTU): ISR por diferencia — ISR del mes con el sueldo ordinario más la parte gravada, menos el ISR del mes sin ella; se timbran como nómina extraordinaria (TipoNomina E, periodicidad 99). | Art. 96 LISR; Guía de llenado del complemento de nómina |
| RN-30 | SDI = salario diario × factor de integración; factor = 1 + (días de aguinaldo + días de vacaciones × % prima vacacional) / 365. SBC = SDI + variables del bimestre anterior; tope 25 UMA; piso: salario mínimo. No integran: despensa hasta 40 % UMA, premios de puntualidad y asistencia hasta 10 % del SBC cada uno, fondo de ahorro con aportación igual, horas extra dentro de los límites legales. | Arts. 27, 28 LSS |
| RN-31 | Cuotas IMSS 2026 (sobre SBC salvo indicación): Enfermedad y maternidad cuota fija 20.40 % de la UMA (patrón); excedente de 3 UMA 1.10 % patrón / 0.40 % obrero; prestaciones en dinero 0.70 % / 0.25 %; gastos médicos de pensionados 1.05 % / 0.375 %; invalidez y vida 1.75 % / 0.625 %; guarderías 1 % patrón; riesgo de trabajo = prima de la empresa (patrón); retiro 2 % patrón; cesantía y vejez patrón 3.150 % a 7.513 % según rango de SBC (tabla 2026), obrero 1.125 %; INFONAVIT 5 % patrón. | Arts. 25, 71-73, 106, 107, 147, 168, 211 LSS; transitorios DOF 20-12-2001 y 16-12-2020; art. 29 LINFONAVIT |
| RN-32 | ISN Puebla: 3 % sobre el total de remuneraciones (costo patronal, no se descuenta al trabajador). | Ley de Hacienda del Estado de Puebla |
| RN-40 | Permisos por rol (ver tabla en el documento de casos de uso). Ningún rol, ni el Proveedor, puede ver contraseñas. Nóminas no puede cambiar salarios; RH no puede autorizar pagos; el Supervisor solo ve a su área. | Principio de separación de funciones |

### 5. Requerimientos no funcionales

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RNF-01 | **Seguridad:** contraseñas con Argon2id; la base rechaza cualquier valor que no sea un hash (`CHECK`). | D | Pr |
| RNF-02 | **Seguridad:** las CLABE y el NSS se muestran enmascarados (solo últimos 4 dígitos) salvo a RH. | Db | De |
| RNF-03 | **Seguridad:** la llave privada del CSD se guarda cifrada (como la entrega el SAT) y su contraseña nunca se guarda en texto plano. | D | In |
| RNF-04 | **Exactitud:** todos los importes con `Decimal` y redondeo a centavos "mitad hacia arriba"; nunca `float`. | D | Pr |
| RNF-05 | **Rendimiento:** calcular la prenómina de 200 empleados en menos de 10 s en la mini PC de referencia. | Db | Pr |
| RNF-06 | **Mantenibilidad:** código explícito y comentado (porqué antes de cada método), funciones de menos de 40 líneas, sin metaprogramación; cobertura de pruebas del motor de cálculo ≥ 90 %. | D | In |
| RNF-07 | **Usabilidad:** interfaz en español, inspirada en SAP Fiori (menú lateral, listas con filtro, formularios por secciones, estados con color); toda acción destructiva pide confirmación. | D | De |
| RNF-08 | **Archivos:** XML, PDF y expedientes se guardan en disco en `almacen/<RFC>/<año>/<tipo>/` con nombre derivado del UUID o folio; la base guarda ruta relativa, tipo MIME, tamaño y SHA-256 para detectar alteraciones. Nunca se guardan binarios en la base. | D | Pr |
| RNF-09 | **Respaldo:** script de respaldo diario de ambas bases (`pg_dump`) y del almacén. | Db | De |
| RNF-10 | **Legal:** aviso de privacidad y tratamiento de datos personales conforme a la LFPDPPP; los datos de prueba son ficticios. | D | In |
| RNF-11 | **Trazabilidad:** cada cálculo guarda la versión de parámetros y de reglas con que se hizo, para poder reproducirlo. | D | Pr |
| RNF-12 | **[v2] Distribución:** ejecutable para Windows con ícono propio e instalador que no requiere permisos de administrador; puede crear las bases de datos en modo demostración o vacío. La configuración (`raya.ini`) y el almacén sobreviven a una reinstalación. | D | De |

### 6. Requerimientos de interfaces externas

| Interfaz | Formato | Dirección |
|---|---|---|
| Escáner QR + Excel **[v2]** | .xlsx o .csv: `fecha_hora,codigo` (una lectura por renglón) | Entrada |
| Reloj checador | .xlsx o .csv: `numero_empleado,fecha,entrada,salida` | Entrada |
| Servidor de correo **[v2]** | SMTP con STARTTLS (opcional; si no hay, buzón de pruebas) | Salida |
| Plantilla de empleados | Excel (.xlsx) con encabezados fijos | Entrada |
| PAC (simulado) | XML CFDI sellado → XML con TimbreFiscalDigital | Ida y vuelta |
| Banco (dispersión) | Texto de ancho fijo por banco | Salida |
| Correo | SMTP local de pruebas (buzón en disco) | Salida |
| Finanzas | Excel de costos por centro de costo | Salida |

### 7. Matriz de trazabilidad (resumen)


| Requerimiento | Caso de uso | Tablas | Módulo de código | Prueba | Estado |
|---|---|---|---|---|---|
| RF-EMP-01..04 | CU-01, CU-22 | empresa, certificado_csd, area, puesto, turno, prestacion | `configuracion` | `test_configuracion` | Cumplido |
| RF-EMP-05 | — | parametro_anual, valor_uma, tarifa_isr, cuota_imss, cuota_cesantia | `bd/04_parametros_2026.sql` | Inspección | Cumplido |
| RF-USR-01..05 | CU-02, CU-02b | usuario, rol, permiso, rol_permiso, intento_acceso, bitacora_auditoria | `acceso` | `test_acceso`, `test_datos_en_bd` | Cumplido |
| RF-USR-06 | CU-20 | codigo_recuperacion | `acceso`, `correo` | `test_acceso` | Cumplido |
| RF-USR-07 | CU-17 | usuario, area_supervisor | `configuracion.Usuarios` | `test_configuracion` | Cumplido |
| RF-EMPL-01..06 | CU-03..CU-07 | empleado, contrato, historial_salario | `empleados`, `validaciones` | `test_validaciones`, `test_datos_en_bd` | Cumplido |
| RF-EMPL-07 | — | v_contratos_por_vencer | `reportes.indicadores` | Captura 02 | Cumplido |
| RF-EMPL-08, 09 | — | archivo, documento | — | — | Versión 1.1 |
| RF-PAG-01..03 | CU-03, CU-08 | cuenta_pago, banco | `empleados._guardar_cuenta` | `test_validaciones` | Cumplido |
| RF-PRE-01..04 | — | prestacion, prestacion_puesto, prestacion_empleado | `nomina._armar_trabajador`, `calculo` | `test_calculo`, `test_datos_en_bd` | Cumplido |
| RF-INC-01, 02, 06 | CU-21 | registro_jornada, archivo | `checador` | `test_checador` | Cumplido |
| RF-INC-03..05 | CU-09, CU-10 | incidencia, tipo_incidencia | `incidencias`, `calculo` | `test_ciclo_nomina`, `test_calculo` | Cumplido |
| RF-CAL-01..09 | CU-11 | periodo, recibo, recibo_concepto | `nomina`, `calculo` | `test_calculo`, `test_ciclo_nomina` | Cumplido |
| RF-CAL-02, 12 (aguinaldo, PTU) | CU-11 | periodo (tipo E), recibo | `nomina._calcular_extraordinaria`, `calculo` | `test_calculo`, `test_ciclo_nomina` | Cumplido |
| RF-CAL-10, 11 | — | — | — | — | Versión 1.1 |
| RF-AUT-01..03 | CU-12, CU-13 | periodo, dispersion | `nomina`, `entrega.dispersar` | `test_ciclo_nomina`, `test_permisos` | Cumplido |
| RF-CFD-01..05 | CU-14 | cfdi, archivo | `cfdi`, `pac_simulado`, `entrega.timbrar` | `test_cfdi`, `test_ciclo_nomina` | Cumplido |
| RF-CFD-06 | — | cfdi (motivo, sustituto) | — | — | Versión 1.1 (el esquema ya lo soporta) |
| RF-REC-01..03, 05 | CU-15 | archivo, correo | `recibo_pdf`, `correo`, `almacen` | Demostración | Cumplido |
| RF-REC-04 | CU-19 | recibo, cfdi | `nomina.mis_recibos` | `test_permisos` | Cumplido |
| RF-REP-01, 04 | CU-16 | v_costo_periodo | `reportes` | `test_permisos`, captura 08 | Cumplido |
| RF-REP-02, 03 | — | — | — | — | Versión 1.1 |


# Parte II · Proceso de negocio


## Proceso de nómina

*22 de octubre de 2026 · Documento RS-NOM-02A · versión 1.0*

### 1. Propósito

Antes de modelar datos o escribir código, se documentó **cómo ocurre la nómina en la
empresa**: quién hace qué, en qué orden y con qué documentos. Los tres diagramas de proceso
(familia P) son la referencia para los casos de uso, el modelo de datos y las pantallas.

### 2. Mapa general

La Figura P1 muestra el proceso de punta a punta en nueve pasos: configurar la empresa,
contratar, registrar asistencia e incidencias, calcular, revisar y autorizar, pagar, timbrar,
entregar el recibo y cerrar el periodo con los reportes de costo y de pagos a IMSS, SAT y
estado. Los dos primeros ocurren una vez; del tercero al noveno se repiten cada periodo.

![Figura P1 · Mapa general del proceso de nómina](../diagramas/proceso/P1_mapa_general.png)

### 3. Configuración inicial

Una sola vez por instalación, de lo general a lo particular: la empresa y su certificado,
los usuarios, los catálogos y finalmente el personal, cuya forma de pago se toma del formato
que el trabajador firma al contratarse (Figura P2).

![Figura P2 · Configuración inicial](../diagramas/proceso/P2_configuracion_inicial.png)

| Paso | Responsable | Documento o evidencia |
|---|---|---|
| Registrar la empresa | Proveedor | Constancia de situación fiscal, tarjeta de registro patronal |
| Cargar el CSD | Proveedor | Archivos .cer y .key del SAT |
| Crear usuarios | Proveedor, Dirección | Contraseña temporal entregada en persona |
| Catálogos y política de prestaciones | Recursos Humanos | Organigrama y tabuladores |
| Alta de cada trabajador | Recursos Humanos | Expediente y formato FP-01 de forma de pago |
| Gafete con código QR | Supervisor | Gafete impreso desde Raya |

### 4. Ciclo de cada periodo

Cada semana (producción, reparto y sucursales) y cada quincena (administración) se repite el
ciclo de la Figura P3, con separación de funciones: quien captura no aprueba, quien calcula no
autoriza y quien autoriza no timbra.

![Figura P3 · Ciclo del periodo](../diagramas/proceso/P3_ciclo_del_periodo.png)

| Día (semana) | Actividad | Responsable |
|---|---|---|
| Lunes a domingo | Lecturas del escáner QR y captura de incidencias | Supervisor |
| Jueves | Aprobación de incidencias | Recursos Humanos |
| Viernes en la mañana | Cálculo de la prenómina y revisión | Nóminas |
| Viernes al mediodía | Autorización | Dirección |
| Viernes en la tarde | Dispersión al banco y timbrado | Nóminas |
| Sábado | Pago y entrega del recibo por correo | Banco y sistema |
| Lunes siguiente | Cierre del periodo | Nóminas |

### 5. Procesos extraordinarios

| Proceso | Cuándo | Base legal |
|---|---|---|
| Aguinaldo | Antes del 20 de diciembre | Art. 87 LFT |
| Participación de utilidades (PTU) | A más tardar en mayo del año siguiente al ejercicio | Arts. 117–131 LFT |
| Actualización de parámetros | Cada enero (salario mínimo) y cada febrero (UMA) | DOF, INEGI, CONASAMI |
| Renovación del CSD | Cada cuatro años | SAT |


# Parte III · Modelo de datos


## Modelo de datos

*28 de octubre de 2026 · Documento RS-NOM-03 · versión 1.1*

### 1. Propósito y alcance

Este documento describe **qué datos guarda Raya, cómo se relacionan y por qué están
organizados así**. Es la referencia para construir, mantener y auditar la base de datos.

| Contenido | Dónde |
|---|---|
| Decisiones de diseño y su justificación | Secciones 2 y 3 |
| Orden en que se llenan los datos (de lo general a lo particular) | Sección 4 |
| Diagrama entidad-relación de las dos bases (pata de gallo), completo y simplificado | Sección 5 |
| Cardinalidades mínimas y máximas, relaciones 1:1 y N:M | Sección 6 |
| Origen de cada dato: quién lo captura y de dónde sale | Sección 7 |
| Reglas de integridad que impone la propia base | Sección 8 |
| Diccionario de datos completo (40 tablas, columna por columna) | Anexo A1 (documento aparte) |

Los diagramas y el diccionario **se generan leyendo la base viva** (herramientas
`diagramas_desde_bd.py` y `diccionario_de_datos.py`): no se dibujan a mano y no pueden
quedar desfasados del esquema.

### 2. Arquitectura de datos

#### 2.1 Dos bases de datos separadas

| Base | Contiene | Por qué separada |
|---|---|---|
| `nomina` | Empresa, personal, asistencia, periodos, recibos, comprobantes fiscales y bitácora | Datos del negocio |
| `nomina_acceso` | Usuarios, roles, permisos, intentos de acceso y códigos de recuperación | Las credenciales viven aparte: un error o una inyección en la parte de nómina no alcanza las contraseñas; se respaldan y se autorizan por separado |

Entre las dos bases no puede haber llaves foráneas (PostgreSQL no las permite entre bases
distintas). Los dos puntos de contacto —`usuario.id_empresa` y `area_supervisor.id_usuario`—
se validan en la aplicación y quedan documentados en el diccionario.

#### 2.2 La aplicación no entra como administrador

La aplicación se conecta con el rol `raya_app`, que **no** es superusuario: solo puede leer
y escribir lo que le conceden los `GRANT` (principio de menor privilegio). En particular,
`raya_app` **no puede modificar ni borrar la bitácora de auditoría**: la escribe un
disparador con permisos propios.

#### 2.3 Los archivos no se guardan dentro de la base

XML, PDF, certificados, contratos firmados y correos se guardan en un **almacén de archivos**
en disco (`almacen/<RFC>/<año>/<categoría>/`). La base guarda solo la referencia: ruta, tipo,
tamaño y su huella SHA-256 (tabla `archivo`). Razones:

1. Los respaldos de la base siguen siendo rápidos y pequeños.
2. La memoria del servidor se dedica a los datos que se consultan, no a documentos.
3. Cada archivo se abre directo con su programa.
4. La huella SHA-256 permite comprobar que nadie alteró un recibo después de timbrarlo.

#### 2.4 Contraseñas: hash, no cifrado

Las contraseñas y los códigos de recuperación se guardan como **hash Argon2id**. Un hash no
se puede revertir: ni el administrador ni quien obtenga un respaldo puede leer una
contraseña. La base lo garantiza con `CHECK (hash_contrasena LIKE '$argon2id$%')`: aunque la
aplicación tuviera un error, la base rechazaría guardar una contraseña en claro.

### 3. Decisiones de diseño

| Decisión | Aplicación en el modelo | Justificación |
|---|---|---|
| Llaves sustitutas | `id_*` con `GENERATED BY DEFAULT AS IDENTITY` | El RFC o la CURP pueden corregirse; una llave que cambia rompería todas las relaciones |
| Llaves naturales como únicas | `UNIQUE` en RFC, CURP, NSS, registro patronal, número de empleado | Impide duplicados sin usarlas como llave |
| Baja lógica | `empleado.estatus` y `fecha_baja`; `usuario.activo` | Los recibos timbrados son evidencia fiscal por cinco años (art. 30 CFF): nada que tenga historia se borra |
| Historial en lugar de sobrescribir | `historial_salario`, `contrato.vigente` | El IMSS y el SAT pueden preguntar cuánto ganaba alguien en cualquier fecha |
| Parámetros por año | `parametro_anual`, `valor_uma`, `tarifa_isr`, `cuota_imss`, `cuota_cesantia` | Los valores de ley cambian cada año; no pueden vivir en el código (restricción R-01) |
| Entidad asociativa con llave propia | `recibo` (periodo × empleado) | El recibo tiene vida propia: conceptos, CFDI, correos |
| N:M con atributos | `recibo_concepto`, `prestacion_puesto`, `prestacion_empleado` | La relación tiene datos propios (importes, valor de la excepción) |
| Índices únicos parciales | Un contrato vigente, una cuenta activa, un CSD activo y un CFDI vigente por recibo | Expresan "solo uno a la vez" sin borrar el historial |
| Restricción al borrar | `ON DELETE RESTRICT` en todas las relaciones del negocio | Un borrado accidental de un padre nunca arrastra a sus hijos |
| Reglas en la base | `CHECK`, disparadores de auditoría, de periodo cerrado y de máquina de estados | Ningún programa, ni una consulta manual, puede saltárselas |
| Trazabilidad del cálculo | `recibo_concepto.detalle` y `periodo.calculado_con` | Cada importe guarda su fórmula y la versión de reglas y parámetros que la produjo |

### 4. Orden de llenado: de lo general a lo particular

Cada área necesita que exista la anterior. Este es también el orden de los scripts de
creación y el orden de captura en una instalación nueva:

| Paso | Área | Qué se registra | Quién | Depende de |
|---|---|---|---|---|
| 1 | Parámetros | UMA, salarios mínimos, tarifa del ISR, cuotas IMSS, días festivos | Proveedor (script anual) | — |
| 2 | Organización | Empresa, áreas, puestos, turnos, certificado de sello digital | Proveedor, luego RH | Parámetros |
| 3 | Archivos | Referencias del almacén (se llenan solas al guardar un archivo) | El sistema | Empresa |
| 4 | Prestaciones | Política de la empresa y excepciones por puesto | RH | Empresa, puestos |
| 5 | Personal | Empleados, contratos, historial salarial, forma de pago, créditos | RH | Áreas, puestos, turnos |
| 6 | Asistencia | Registro de jornada (checador) e incidencias | Supervisor, RH | Empleados |
| 7 | Nómina | Periodos, recibos, conceptos, dispersión | Nóminas, Dirección | Todo lo anterior |
| 8 | Fiscal | CFDI timbrados y correos | Nóminas, PAC | Recibos |
| — | Auditoría | Bitácora de cambios | Disparadores | Todas |

### 5. Diagrama entidad-relación

El modelo completo cabe en **un solo diagrama** con las 40 tablas de las dos bases y sus 55
llaves foráneas, en notación **pata de gallo**. Se entrega en dos versiones:

| Versión | Qué muestra | Para qué sirve |
|---|---|---|
| Simplificada (Figura R2) | Por tabla, solo sus llaves: primaria, foráneas y únicas; las demás columnas se resumen como "+ N atributos" | Ver de un vistazo cómo se une todo; es la que se proyecta en una exposición |
| Completa (Figura R1) | Todas las columnas de todas las tablas, con su tipo de dato y si son obligatorias | Construir, revisar o auditar la base; el detalle de cada columna está en el Anexo A1 |

#### 5.1 Cómo leer el diagrama

| Notación | Significado |
|---|---|
| Recuadro con columnas | Una tabla: nombre arriba; abajo, cada columna con su tipo |
| Color del encabezado | Área a la que pertenece la tabla (la leyenda de colores va arriba del diagrama) |
| PK / FK / UQ al margen | Llave primaria / llave foránea / valor único |
| Negritas · subrayado | Columna obligatoria (`NOT NULL`) · columna de la llave primaria |
| `||` en el extremo de una línea | Exactamente uno |
| `|o` en el extremo de una línea | Cero o uno |
| `<o` (la "pata de gallo") en el extremo | Cero o muchos |
| Texto sobre la línea | El verbo de la relación ("emplea", "firma", "cobra"...) |
| Recuadro punteado "archivo · atajo" | La tabla `archivo` (ver 2.3), a la que apuntan seis tablas de cuatro áreas |
| "→ tabla (otra base)" junto a una columna | Referencia a la otra base, sin llave foránea (ver 2.1) |
| Recuadros punteados grandes | Las dos bases: `nomina` y `nomina_acceso` |

Dos decisiones de dibujo merecen explicación:

* **Los atajos de `archivo`.** Seis tablas guardan nueve referencias a `archivo` (el CFDI, por
  ejemplo, una a su XML y otra a su PDF). Si esas nueve líneas salieran de un solo recuadro,
  los cruces de líneas del diagrama se duplicarían (se midió). Por eso `archivo` se dibuja
  completo una vez y, junto a cada tabla que lo usa, aparece un atajo con solo su nombre. La
  línea y su cardinalidad son las mismas; solo se acorta el camino. Herramientas como Oracle
  Data Modeler hacen lo mismo con las tablas que usa todo el modelo.
* **Sin línea entre las dos bases.** PostgreSQL no permite llaves foráneas entre bases
  distintas, así que entre `nomina` y `nomina_acceso` no hay relación que dibujar. Las tres
  columnas que guardan un identificador de la otra base (`usuario.id_empresa`,
  `usuario.id_empleado` y `area_supervisor.id_usuario`) lo dicen junto a su nombre, y la
  aplicación valida que el identificador exista.

La bitácora de auditoría aparece sin líneas a propósito: guarda el nombre de la tabla y el
identificador del renglón afectado, para seguir registrando aunque el renglón cambie o se
borre.

El diagrama **se genera leyendo la base viva** (`diagramas_desde_bd.py`), así que no puede
quedar desfasado del esquema. El programa prueba varios acomodos, descarta los que pasan una
línea por encima de una tabla y se queda con el de menos cruces. Cada versión se entrega en
PNG, en SVG y PDF (vectoriales: se amplían sin perder nitidez y son los que conviene imprimir
en tabloide o en plotter), y con su fuente editable (`.dot`), en `diagramas/datos/`.

#### 5.2 Versión simplificada

![Figura R2 · Modelo entidad-relación simplificado: las 40 tablas con sus llaves](../diagramas/datos/R2_modelo_simplificado.svg)

#### 5.3 Versión completa

![Figura R1 · Modelo entidad-relación completo: las 40 tablas con todas sus columnas](../diagramas/datos/R1_modelo_completo.svg)

### 6. Cardinalidades

#### 6.1 Relaciones principales (mínimo y máximo de cada lado)

La cardinalidad mínima del lado hijo sale de la propia base: si la llave foránea es
`NOT NULL`, el hijo siempre tiene padre (mínimo 1); si admite nulos, puede no tenerlo
(mínimo 0). La máxima del lado hijo es 1 cuando la llave foránea además es `UNIQUE`.

| Padre | Verbo | Hijo | Padre por hijo (mín, máx) | Hijos por padre (mín, máx) | Nota |
|---|---|---|---|---|---|
| empresa | organiza | area | (1, 1) | (1, N) | Al menos un área para operar |
| empresa | define | puesto | (1, 1) | (1, N) | |
| empresa | programa | turno | (1, 1) | (1, N) | |
| empresa | emplea | empleado | (1, 1) | (0, N) | Arranca vacía |
| area | adscribe | empleado | (1, 1) | (0, N) | |
| puesto | ocupa | empleado | (1, 1) | (0, N) | |
| turno | cubre | empleado | (1, 1) | (0, N) | |
| empleado | es jefe de | empleado | (0, 1) | (0, N) | Relación recursiva; el director no tiene jefe |
| empleado | firma | contrato | (1, 1) | (1, N) | Solo uno vigente (índice parcial) |
| empleado | percibe | historial_salario | (1, 1) | (1, N) | Un renglón por cambio |
| empleado | elige | cuenta_pago | (1, 1) | (1, N) | Solo una activa (índice parcial) |
| empleado | adeuda | credito | (1, 1) | (0, N) | |
| empleado | presenta | incidencia | (1, 1) | (0, N) | |
| empleado | checa | registro_jornada | (1, 1) | (0, N) | |
| periodo | incluye | recibo | (1, 1) | (0, N) | |
| empleado | cobra | recibo | (1, 1) | (0, N) | Uno por periodo (`UNIQUE (id_periodo, id_empleado)`) |
| recibo | desglosa | recibo_concepto | (1, 1) | (1, N) | |
| recibo | ampara | cfdi | (1, 1) | (0, N) | Solo uno vigente (índice parcial) |
| cfdi | entrega | correo | (0, 1) | (0, N) | El correo puede no llevar CFDI |
| incidencia | se aplica en | periodo | (0, 1) | (0, N) | Nula hasta que se calcula |

#### 6.2 Relaciones uno a uno (1:1)

Se implementan con una llave foránea **única**; todas vinculan un registro con su archivo:

| Tabla | Columna | Archivo al que apunta |
|---|---|---|
| certificado_csd | id_archivo_cer, id_archivo_key | El .cer y el .key del CSD |
| documento | id_archivo | El documento del expediente |
| cfdi | id_archivo_xml, id_archivo_pdf | El XML timbrado y su representación impresa |
| dispersion | id_archivo | El layout bancario |
| correo | id_archivo_eml | La copia del correo enviado |
| cfdi | id_cfdi_sustituto | El CFDI que sustituye a uno cancelado |

#### 6.3 Relaciones muchos a muchos (N:M) y cómo se resolvieron

| Relación conceptual | Tabla puente | Atributos propios |
|---|---|---|
| Recibo — Concepto | `recibo_concepto` | importe gravado, importe exento, cantidad, detalle (fórmula) |
| Prestación — Puesto | `prestacion_puesto` | valor para ese puesto |
| Prestación — Empleado | `prestacion_empleado` | valor para ese empleado, vigencia |
| Área — Usuario supervisor | `area_supervisor` | — (entre bases: sin llave foránea al usuario) |
| Rol — Permiso | `rol_permiso` (base de acceso) | — |
| Periodo — Empleado | `recibo` | Se promovió a **entidad** con llave propia porque el recibo tiene relaciones propias |

### 7. Origen de los datos

| Dato | Lo captura o genera | Fuente | Frecuencia |
|---|---|---|---|
| UMA, salarios mínimos, tarifas, cuotas | Proveedor | DOF, INEGI, CONASAMI, SAT (Anexo 8 RMF), LSS | Anual |
| Días festivos | Proveedor | Art. 74 LFT | Anual |
| Empresa, registro patronal, prima de riesgo | Proveedor | Constancia fiscal, IMSS | Al instalar; prima cada año |
| CSD | Proveedor | SAT (archivos .cer y .key) | Cada 4 años |
| Áreas, puestos, turnos, política de prestaciones | Recursos Humanos | Dirección de la empresa | Ocasional |
| Empleado, contrato, salario | Recursos Humanos | Expediente de contratación | Al contratar y al cambiar |
| Forma de pago | Recursos Humanos | Formato FP-01 firmado por el trabajador | Al contratar y al cambiar |
| Créditos INFONAVIT/FONACOT, pensión | Recursos Humanos | Avisos de retención, oficio del juzgado | Cuando llegan |
| Registro de jornada | El sistema | Excel del escáner QR o reloj checador | Diario |
| Incidencias | Supervisor (propuestas del checador) | Su área | Diario |
| Aprobación de incidencias | Recursos Humanos | — | Cada periodo |
| Periodo | Nóminas | Calendario de pago | Cada periodo |
| Recibos y conceptos | Motor de cálculo | Todo lo anterior | Cada cálculo |
| Autorización | Dirección | Resumen del periodo | Cada periodo |
| Dispersión | El sistema | Recibos autorizados | Cada periodo |
| CFDI y timbre | El sistema y el PAC | Recibos | Cada periodo |
| Correos | El sistema | CFDI | Cada periodo |
| Bitácora de auditoría | Disparadores | Cualquier cambio | Siempre |
| Usuarios | Proveedor, Dirección | — | Ocasional |

### 8. Integridad que impone la base

| Mecanismo | Ejemplos | Qué evita |
|---|---|---|
| `CHECK` de formato | RFC, CURP, NSS, CLABE, código postal | Identificadores mal escritos |
| `CHECK` de ley | Aguinaldo y primas ≥ mínimo de ley; horas de jornada por tipo; prueba ≤ 180 días; contratos temporales con fecha de fin | Políticas por debajo de la ley |
| `CHECK` de coherencia | `neto = percepciones + otros pagos − deducciones`; neto ≥ 0; CLABE del banco elegido; estado del CFDI con UUID | Importes que no cuadran |
| `CHECK` de separación de funciones | `revisada_por <> capturada_por` en incidencias | Que alguien apruebe lo que él mismo capturó |
| Índices únicos parciales | Un contrato vigente, una cuenta activa, un CSD activo, un CFDI vigente | Duplicidad de lo "vigente" |
| Disparador de auditoría | Todas las tablas de negocio | Cambios sin rastro |
| Disparador de periodo cerrado | `recibo`, `recibo_concepto` | Modificar una nómina ya autorizada |
| Disparador de máquina de estados | `periodo.estado` | Saltos no permitidos (por ejemplo, reabrir un periodo cerrado), incluso como superusuario |
| `ON DELETE RESTRICT` | Todas las relaciones del negocio | Borrados en cascada accidentales |
| Permisos (`GRANT` / `REVOKE`) | `raya_app` sin acceso de escritura a la bitácora | Que la aplicación borre su propio rastro |

El detalle de cada regla, tabla por tabla, está en el **Anexo A1 · Diccionario de datos**.


# Parte IV · Comportamiento del sistema


## Especificación de casos de uso

*21 de octubre de 2026 · Documento RS-NOM-04 · versión 1.0*

### 1. Propósito

Cada caso de uso describe **una meta de un actor** y todos los caminos para alcanzarla o para
fallar con un mensaje claro. Los requerimientos (RF) y reglas (RN) citados están en RS-NOM-01;
los diagramas de casos de uso son U08a y U08b; los de secuencia, U11a a U11d.

**Nomenclatura de los flujos.** *FP* flujo principal; *FA-n* flujo alterno (otro camino que
también termina bien); *FE-n* flujo de excepción (el caso termina sin lograr la meta y el
sistema explica por qué). El paso donde se desvía se indica entre paréntesis.

![Figura U08a · Casos de uso: configuración, personal e incidencias](../diagramas/uml/U08a_casos_de_uso_personal.png)

![Figura U08b · Casos de uso: ciclo de nómina, timbrado y reportes](../diagramas/uml/U08b_casos_de_uso_nomina.png)

### 2. Actores

| Actor | Tipo | Descripción |
|---|---|---|
| Proveedor | Primario | Soporte de Raya: instala, registra la empresa y su CSD, crea los primeros usuarios |
| Dirección | Primario | Autoriza o rechaza cada nómina; administra usuarios; consulta todo |
| Recursos Humanos | Primario | Personal, contratos, catálogos y aprobación de incidencias |
| Nóminas | Primario | Calcula, dispersa, timbra y cierra |
| Supervisor | Primario | Captura incidencias de sus áreas; importa el checador |
| Finanzas | Primario | Consulta costos |
| Empleado | Secundario | Recibe su recibo; consulta sus recibos |
| PAC (simulado) | Sistema externo | Valida y timbra el CFDI |
| Servidor de correo | Sistema externo | Entrega correos (modo real) |

### 3. Configuración y acceso

#### CU-01 Registrar empresa y su CSD

| Campo | Contenido |
|---|---|
| Actor | Proveedor |
| Objetivo | Dejar la instalación lista para operar con los datos fiscales de la empresa |
| Precondición | Instalación nueva (sin empresa); sesión del Proveedor |
| Requerimientos | RF-EMP-01, RF-EMP-02, RF-EMP-03 |
| Pantalla | Configuración › 1 Empresa y 2 Certificado (captura 11) |

**FP.** 1. El sistema detecta que no hay empresa y abre Configuración. 2. El Proveedor captura
RFC, razón social, registro patronal, clase y prima de riesgo, estado, código postal, zona
salarial y tasa del impuesto sobre nómina. 3. El sistema valida todos los datos y muestra
todos los errores juntos. 4. El sistema registra la empresa y le asigna las prestaciones de
ley en su mínimo (aguinaldo 15 días, prima vacacional 25 %, prima dominical 25 %). 5. El
Proveedor elige el `.cer`, el `.key` y escribe la contraseña de la llave. 6. El sistema
comprueba que la contraseña abre la llave, que la llave corresponde al certificado, que está
vigente y que es del RFC de la empresa. 7. El sistema guarda ambos archivos en el almacén y
marca el certificado como activo. La contraseña no se guarda.

- **FA-1 (5)** Se registra un certificado nuevo cuando el anterior vence: el anterior queda
  inactivo y se conserva.
- **FE-1 (3)** RFC de persona física, fecha imposible o dígito verificador incorrecto: se
  indica el campo y la regla.
- **FE-2 (1)** Ya existe una empresa: "una instalación atiende a una sola empresa".
- **FE-3 (6)** Contraseña equivocada, llave de otro certificado, certificado vencido o de
  otro RFC: mensaje específico; no se guarda nada.

#### CU-02 Iniciar sesión

| Campo | Contenido |
|---|---|
| Actor | Cualquier usuario |
| Requerimientos | RF-USR-01, RF-USR-02, RF-USR-03 |
| Diagrama | U11a (secuencia) |

**FP.** 1. El usuario escribe correo y contraseña. 2. El sistema compara la contraseña contra
su hash Argon2id. 3. Registra el intento exitoso, reinicia el contador de fallos y carga los
permisos del rol. 4. Muestra el menú con las opciones que el rol permite.

- **FA-1 (3)** El usuario debe cambiar su contraseña (primer acceso o contraseña temporal):
  se ejecuta CU-02b antes de continuar.
- **FE-1 (2)** Correo inexistente o contraseña incorrecta: el mismo mensaje en ambos casos,
  para no revelar qué correos existen; se suma un fallo.
- **FE-2 (2)** Cinco fallos seguidos: la cuenta se bloquea 15 minutos.
- **FE-3 (1)** Usuario desactivado: se informa que hable con el administrador.
- **FE-4 (1)** Sin conexión con la base: se indica que PostgreSQL no responde.

#### CU-02b Cambiar contraseña

**FP.** 1. El usuario escribe su contraseña actual y la nueva dos veces. 2. El sistema
comprueba la actual, valida la nueva (10 caracteres o más, con letras y números) y guarda su
hash. **FE-1** Actual incorrecta. **FE-2** Las nuevas no coinciden. **FE-3** La nueva no cumple
la política.

#### CU-20 Recuperar contraseña con código

| Campo | Contenido |
|---|---|
| Actor | Cualquier usuario |
| Requerimientos | RF-USR-06 |
| Pantalla | Inicio de sesión › ¿Olvidaste tu contraseña? (captura 10) |

**FP.** 1. El usuario escribe su correo y pide un código. 2. El sistema genera un código de seis
dígitos al azar, guarda solo su hash con vencimiento de 15 minutos y lo envía al correo.
3. El usuario escribe el código y su contraseña nueva dos veces. 4. El sistema verifica el
código, lo marca como usado, guarda la contraseña nueva, desbloquea la cuenta y registra el
evento.

- **FA-1 (1)** El correo no existe: el sistema responde exactamente lo mismo que en el paso 2
  (no revela si la cuenta existe) y no envía nada.
- **FA-2 (2)** Se pide un segundo código: el anterior deja de valer.
- **FE-1 (4)** Código incorrecto: se suma un intento; al tercero el código se invalida.
- **FE-2 (4)** Código vencido o ya usado: se pide uno nuevo.

#### CU-17 Administrar usuarios y roles

| Campo | Contenido |
|---|---|
| Actores | Proveedor, Dirección |
| Requerimientos | RF-USR-07 |
| Pantalla | Configuración › 4 Usuarios (captura 13) |

**FP.** 1. El administrador captura correo, nombre y rol. 2. El sistema crea el usuario con
una contraseña temporal generada al azar, la muestra una sola vez y obliga a cambiarla en el
primer acceso. 3. Si el rol es Supervisor, se le asignan sus áreas.

- **FA-1** Restablecer: genera una temporal nueva y desbloquea la cuenta.
- **FA-2** Desactivar o reactivar: el usuario no se borra (su historia en la bitácora se
  conserva).
- **FE-1 (2)** El correo ya existe: no se sobrescribe a nadie.
- **FE-2 (1)** Dirección intenta crear un usuario Proveedor: no está permitido.
- **FE-3** Un usuario intenta desactivarse a sí mismo: no está permitido.

#### CU-22 Administrar áreas, puestos y turnos

**FP.** RH (o el Proveedor al instalar) agrega áreas (clave y nombre), puestos (tabulador de
salario y riesgo) y turnos (tipo de jornada, horario y horas). **FE-1** Clave o nombre
repetido. **FE-2** Tabulador que empieza debajo del salario mínimo (art. 90 LFT). **FE-3**
Horas por encima del máximo de la jornada (8 diurna, 7 nocturna, 7.5 mixta; art. 61 LFT).

### 4. Personal

#### CU-03 Dar de alta a un empleado

| Campo | Contenido |
|---|---|
| Actor | Recursos Humanos |
| Incluye | CU-07 Registrar contrato; Validar RFC, CURP, NSS y CLABE; CU-08 Registrar forma de pago |
| Requerimientos | RF-EMPL-01, 02, 06; RF-PAG-01..03 |
| Diagrama | U11d (secuencia) · Pantalla: Empleados › Nuevo (captura 14) |

**FP.** 1. RH captura datos personales, puesto y contrato, y la forma de pago del formato
FP-01 firmado por el trabajador. 2. El sistema valida dígitos verificadores, salario contra el
mínimo vigente, fechas del contrato y la CLABE contra el banco. 3. En una sola transacción
registra empleado, contrato, primer renglón del historial salarial (con su salario diario
integrado) y cuenta de pago. 4. Confirma el alta.

- **FA-1 (1)** Contrato por obra, tiempo determinado o temporada: se exige fecha de término.
- **FA-2 (1)** Contrato a prueba o de capacitación inicial: se exige la fecha de fin de la
  modalidad, máximo 180 días.
- **FA-3 (1)** El trabajador eligió efectivo o cheque: no se piden banco ni CLABE.
- **FE-1 (2)** Errores de validación: se muestran todos juntos y no se guarda nada.
- **FE-2 (3)** RFC, CURP, NSS o número de empleado ya registrados: la base lo rechaza con el
  nombre de la regla.

#### CU-04 Consultar empleados

**FP.** RH, Dirección o Nóminas buscan por número, nombre, RFC o área; pueden incluir bajas.
La CLABE se muestra enmascarada (últimos cuatro dígitos).

#### CU-05 Cambiar datos o salario

**FP.** 1. RH edita datos personales, área, puesto o turno. 2. Si cambió el salario, el sistema
exige el permiso de salarios, actualiza el contrato y agrega un renglón al historial con fecha
y motivo. **FE-1** El rol no tiene permiso de salarios (Nóminas). **FE-2** Datos inválidos.
Identidad (RFC, CURP, NSS) y tipo de contrato no se editan aquí.

#### CU-06 Dar de baja a un empleado

**FP.** RH elige el motivo del catálogo; el sistema registra fecha y motivo, marca el contrato
como no vigente y el empleado deja de entrar a los cálculos. Nada se borra. **FE-1** El
empleado ya estaba de baja.

#### CU-08 Cambiar la forma de pago

**FP.** El trabajador entrega un formato FP-01 nuevo; RH registra banco y CLABE (o efectivo) con
la evidencia. La cuenta anterior queda inactiva y se conserva. **FE-1** CLABE inválida o de
otro banco. **FE-2** Sin evidencia del consentimiento (art. 101 LFT).

### 5. Asistencia e incidencias

#### CU-21 Importar el checador y proponer incidencias

| Campo | Contenido |
|---|---|
| Actores | Supervisor, Recursos Humanos |
| Requerimientos | RF-INC-01, RF-INC-02, RF-INC-06 |
| Pantalla | Incidencias › Checador (captura 15) |

**FP.** 1. El usuario elige el Excel del escáner QR. 2. El sistema reconoce el formato, toma las
lecturas de los empleados que le corresponden, descarta lecturas dobles (menos de 2 minutos)
y arma entradas y salidas, incluidas las que cruzan la medianoche. 3. Guarda el registro de
jornada y el archivo original en el almacén. 4. A petición, compara la semana contra el turno
de cada trabajador y propone faltas, retardos (más de 10 minutos) y horas extra (media hora o
más). 5. El supervisor marca las que procedan y se capturan como incidencias pendientes de
aprobación.

- **FA-1 (1)** Archivo de reloj checador (entrada y salida en el mismo renglón).
- **FA-2 (2)** Códigos de otras áreas o inexistentes: se reportan y se ignoran.
- **FA-3 (2)** Jornada sin salida: se guarda abierta y se reporta.
- **FE-1 (1)** Formato distinto de .xlsx o .csv, o columnas no reconocidas.

#### CU-09 Capturar una incidencia

**FP.** El supervisor elige trabajador (solo de sus áreas), tipo, fecha, cantidad y, si aplica,
monto o folio del IMSS. **FE-1** El trabajador no es de sus áreas. **FE-2** Cantidad no
positiva. **FE-3** Incapacidad sin folio.

#### CU-10 Aprobar o rechazar una incidencia

**FP.** RH revisa la incidencia y la aprueba; solo las aprobadas entran al cálculo. **FA-1**
La rechaza con motivo obligatorio. **FE-1** Intenta aprobar una incidencia que él mismo
capturó (separación de funciones, regla en la base). **FE-2** Ya estaba revisada.

### 6. Ciclo de nómina

#### CU-11 Calcular la prenómina

| Campo | Contenido |
|---|---|
| Actor | Nóminas |
| Requerimientos | RF-CAL-01..09 |
| Diagramas | U11b (secuencia), U09 (actividad), U10a (estados) |

**FP.** 1. Nóminas elige un periodo abierto y pide calcular. 2. El sistema carga los parámetros
del año, las incidencias aprobadas y los trabajadores activos de esa periodicidad. 3. Para cada
trabajador resuelve su política (empresa, luego puesto, luego empleado), calcula percepciones,
ISR y subsidio, cuotas IMSS, deducciones por prelación y costo patronal. 4. Guarda recibos y
conceptos con su fórmula, y anota con qué versión de reglas y parámetros se calculó. 5. Muestra
el resumen y los avisos.

- **FA-1 (1)** Periodo ya calculado o rechazado: se recalcula completo; los recibos anteriores
  se reemplazan en la misma transacción.
- **FA-2 (3)** Un descuento no alcanza: se difiere y se avisa (la pensión alimenticia nunca).
- **FA-3 (3)** Horas extra por encima del máximo legal: no se pagan y se avisa.
- **FE-1 (1)** Periodo autorizado o posterior: ya no se puede recalcular.
- **FE-2 (2)** No hay parámetros cargados para el año.
- **FE-3** Cualquier error a la mitad: no queda ningún recibo a medias (todo o nada).

#### CU-12 Autorizar o rechazar el pago

**FP.** Nóminas envía a autorización; Dirección revisa el resumen (empleados, percepciones,
deducciones, neto y costo) y autoriza. Los importes quedan congelados. **FA-1** Dirección
rechaza con motivo: el periodo regresa a Nóminas para corregir y recalcular. **FE-1** El
periodo no está en espera de autorización.

#### CU-13 Generar la dispersión bancaria

**FP.** Con el periodo autorizado, el sistema genera un layout por banco y un listado de
efectivo, los guarda en el almacén y marca el periodo como pagado. **FE-1** El periodo no está
autorizado.

#### CU-14 Timbrar los recibos

| Campo | Contenido |
|---|---|
| Actores | Nóminas, PAC |
| Incluye | Sellar con el CSD; CU-15 Entregar recibo |
| Requerimientos | RF-CFD-01..05 |
| Diagramas | U11c (secuencia), U12 (comunicación), U10b E3 (estados del CFDI) |

**FP.** 1. Nóminas escribe la contraseña de la llave del CSD. 2. Para cada recibo sin CFDI
vigente, el sistema arma el XML (CFDI 4.0 con nómina 1.2), calcula la cadena original con las
XSLT del SAT, lo sella y lo envía al PAC. 3. El PAC valida esquema, certificado, sello, RFC y
fecha, y devuelve el timbre con UUID. 4. El sistema guarda XML y PDF en el almacén, registra
el CFDI y envía el correo (CU-15). 5. Si todos quedaron timbrados, el periodo pasa a timbrado.

- **FA-1 (3)** El PAC rechaza un recibo: se guarda el código de error y se sigue con los
  demás; el periodo queda pagado para reintentar sin duplicar folios.
- **FE-1 (1)** Contraseña incorrecta o certificado vencido: no se timbra nada.

#### CU-15 Entregar el recibo

**FP.** El sistema arma el correo con formato, el PDF y el XML, y lo entrega al trabajador. En
modo real lo envía por el servidor de correo; en modo de prueba lo deja en el buzón local. El
registro guarda el modo y a quién llegó. **FA-1** Redirección configurada: llega a la bandeja
de revisión. **FE-1** El servidor de correo no responde: el recibo queda timbrado y el correo
se marca con error para reenviarlo.

#### CU-18 Cerrar el periodo

**FP.** Con todo timbrado, Nóminas cierra el periodo; desde ese momento la base rechaza
cualquier cambio a sus recibos y cualquier salto de estado, incluso del superusuario.

#### CU-16 Consultar el costo por centro de costo

**FP.** Finanzas o Dirección eligen un periodo y ven, por área, trabajadores, neto, costo
patronal y costo total. **FA-1** Exporta a Excel.

#### CU-19 Consultar mis recibos

**FP.** El empleado entra con su usuario y ve la lista de sus recibos timbrados; abre el PDF o
descarga el XML. *(Prioridad Debería; ver estado en RS-NOM-01, matriz de trazabilidad.)*


## Catálogo de diagramas UML

*22 de octubre de 2026 · Documento RS-NOM-09 · versión 1.0*

### 1. Cómo está organizado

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

### 2. Estructura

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

### 3. Comportamiento

Los diagramas de casos de uso (U08a y U08b) están en el documento RS-NOM-04 junto con la
especificación de cada caso.

![Figura U09 · Actividad: cómo calcula el motor un recibo](../diagramas/uml/U09_actividad_calcular_recibo.png)

La máquina de estados del periodo (U10a) está impuesta en la base de datos por un disparador:
cualquier salto que no aparece en el diagrama se rechaza.

![Figura U10a · Estados del periodo](../diagramas/uml/U10a_estados_periodo.png)

![Figura U10b · Estados de incidencia, CFDI y empleado](../diagramas/uml/U10b_estados_incidencia_cfdi_empleado.png)

### 4. Interacción

![Figura U11a · Secuencia: iniciar sesión](../diagramas/uml/U11a_secuencia_iniciar_sesion.png)

![Figura U11b · Secuencia: calcular la prenómina](../diagramas/uml/U11b_secuencia_calcular_prenomina.png)

![Figura U11c · Secuencia: timbrar los recibos](../diagramas/uml/U11c_secuencia_timbrar.png)

![Figura U11d · Secuencia: dar de alta a un empleado](../diagramas/uml/U11d_secuencia_alta_empleado.png)

![Figura U12 · Comunicación: timbrar un recibo](../diagramas/uml/U12_comunicacion_timbrado.png)

![Figura U13 · Interacción general: un periodo de principio a fin](../diagramas/uml/U13_interaccion_general.png)

![Figura U14 · Tiempos: la semana 43](../diagramas/uml/U14_tiempos_semana_de_nomina.png)

### 5. Navegación y pantallas

![Figura N01 · Mapa de navegación por rol](../diagramas/pantallas/N01_mapa_de_navegacion.png)

Los bocetos (W) se dibujaron antes de programar las pantallas; las capturas reales están en el
manual de usuario (RS-NOM-07).

![Figura W01 · Bocetos: acceso, cambio de contraseña e inicio](../diagramas/pantallas/W01_acceso_e_inicio.png)

![Figura W02 · Bocetos: empleados](../diagramas/pantallas/W02_empleados.png)

![Figura W03 · Bocetos: incidencias, nómina y reportes](../diagramas/pantallas/W03_incidencias_nomina_reportes.png)


# Parte V · Construcción y calidad


## Arquitectura, código y método de trabajo

*21 de octubre de 2026 · Documento RS-NOM-05 · versión 1.0*

### 1. Vista general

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

### 2. Por qué esta arquitectura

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

### 3. Mapa del código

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

### 4. Convenciones de código (código limpio)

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

### 5. Método de trabajo

#### 5.1 Metodología híbrida

| Etapa | Método | Por qué |
|---|---|---|
| Requerimientos | Cascada: entrevista cerrada (RS-NOM-00) y SRS (RS-NOM-01) | Casi todo está escrito en la ley; conviene fijarlo de una vez |
| Construcción | Iteraciones cortas tipo Scrum, una por fase | Los valores de ley cambian cada año y el cliente ajusta al ver el sistema |
| Cada iteración | Prueba primero, código mínimo, refactorización, diagrama y bitácora | Calidad verificable en cada paso |

#### 5.2 Control de versiones

| Elemento | Convención |
|---|---|
| Ramas | `main` (lo entregado), `develop` (lo integrado), `fase/NN-nombre` (cada fase) |
| Integración | Cada fase termina en una solicitud de integración (*pull request*) hacia `develop`, con descripción en `profesional/pull_requests/` |
| Versiones | SemVer `MAYOR.MENOR.PARCHE` (archivo `VERSION`); la entrega inicial es 1.0.0 |
| Mensajes de commit | *Conventional Commits*: `feat:`, `fix:`, `docs:`, `build:`, `test:` |
| Documentos | Cada versión anterior de un documento se mueve a `Workbench/trashcan` con sufijo `_vN` |
| Repositorio remoto | GitHub privado, publicado al cierre del proyecto |

#### 5.3 Herramientas propias de apoyo

| Herramienta | Qué hace |
|---|---|
| `diagramas_desde_bd.py` | Dibuja el diagrama E-R de las dos bases (completo y simplificado) leyendo la base viva, y busca el acomodo con menos cruces |
| `diccionario_de_datos.py` | Genera el diccionario de datos desde la base y los scripts |
| `casos_de_uso_svg.py` | Dibuja los diagramas de casos de uso con acomodo fijo y revisión de cruces |
| `md_word.py` | Convierte los documentos de Markdown a Word y PDF con la plantilla corporativa |
| `capturar_pantallas.py` | Abre la aplicación y fotografía cada pantalla para el manual |
| `empaquetar.ps1` | Compila el ejecutable y el instalador |

### 6. Seguridad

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


## Registro de patrones y de flujos alternos

*21 de octubre de 2026 · Documento RS-NOM-06 · versión 1.0*

### 1. Propósito

Este registro deja por escrito **qué soluciones conocidas se usaron y dónde** (patrones), y
**todo lo que puede salir distinto al camino feliz** (flujos alternos y de excepción), con el
lugar del código que lo atiende y la prueba que lo comprueba. Sirve para mantener el sistema
sin redescubrir por qué se hizo cada cosa.

### 2. Patrones de diseño de software

| Patrón | Dónde | Problema que resuelve |
|---|---|---|
| Capa de servicios (*Service Layer*) | `Empleados`, `Nomina`, `Entrega`, `Incidencias`, `Configuracion`, `Checador` | Un lugar por caso de uso para permisos, validación y transacción; la pantalla solo llama |
| Núcleo funcional, cáscara imperativa | `calculo.py` (puro) dentro de `nomina.py` (con base) | Las reglas de ley se prueban sin base ni pantalla |
| Objeto de valor (*Value Object*) | `Trabajador`, `Politica`, `Parametros`, `Concepto`, `Recibo` (dataclasses) | Datos del cálculo agrupados y sin identidad propia |
| Fachada (*Facade*) | `Entrega.timbrar()` | Una llamada coordina XML, sello, PAC, almacén, PDF y correo |
| Adaptador / sustituto (*Adapter*, *Test Double*) | `PacSimulado`; `correo.entregar()` (SMTP o buzón) | El servicio real se cambia sin tocar a quien lo usa |
| Máquina de estados (*State*) | `periodo.estado` con disparador; `cfdi.estado`; `incidencia.estado` | Solo los saltos permitidos; diagramas U10a y U10b |
| Política resuelta por precedencia | `_armar_trabajador`: empresa < puesto < empleado | Excepciones sin duplicar la política completa |
| Cadena de prioridad | `_deducciones_por_prelacion` | Cobrar en el orden de ley y diferir lo que no alcanza |
| Control de acceso por roles (RBAC) | `rol`, `permiso`, `rol_permiso`; `Sesion.puede()` | Cambiar facultades sin tocar código |
| Defensa en profundidad | Permiso en pantalla, en servicio y regla en la base | Un descuido en una capa no abre la puerta |
| Menor privilegio | Rol `raya_app` sin superusuario ni escritura en la bitácora | Limita el daño de un error o un ataque |

### 3. Patrones de diseño de datos

| Patrón | Dónde | Problema que resuelve |
|---|---|---|
| Llave sustituta + llave natural única | Todas las entidades | Corregir un RFC no rompe relaciones |
| Baja lógica (*soft delete*) | `empleado.estatus`, `usuario.activo` | Conservar la historia fiscal y de auditoría |
| Historial con vigencia (*effective dating*) | `historial_salario`, `valor_uma.vigente_desde`, `parametro_anual` | Saber qué valía en cualquier fecha |
| "Uno vigente" con índice único parcial | Contrato, cuenta de pago, CSD, CFDI | Un solo activo sin borrar los anteriores |
| Entidad asociativa | `recibo` (periodo × empleado) | La relación tiene vida propia |
| Tabla puente con atributos | `recibo_concepto`, `prestacion_puesto`, `prestacion_empleado` | N:M con datos propios |
| Tablas de parámetros por año | Área Parámetros | La ley cambia cada año sin cambiar código |
| Bitácora por disparador (*audit log*) | `bitacora_auditoria` | Quién cambió qué, antes y después |
| Referencia a archivo externo con huella | `archivo` (ruta + SHA-256) | Documentos fuera de la base y verificables |
| Catálogos oficiales | `banco`, `concepto` con claves SAT, `tipo_incidencia` | Coincidir con el SAT sin traducir |
| Trazabilidad del cálculo | `recibo_concepto.detalle`, `periodo.calculado_con` | Explicar y reproducir cualquier importe |

### 4. Patrones de interfaz

| Patrón | Pantalla | Fuente de inspiración |
|---|---|---|
| Menú lateral por rol | Todas | SAP Fiori: *launchpad* |
| Tarjetas de indicadores | Inicio | Fiori: *tiles* |
| Lista con filtro y acciones | Empleados, Incidencias, Usuarios | Fiori: *list report* |
| Página de objeto por secciones | Formulario de empleado | Fiori: *object page* |
| Maestro-detalle | Nómina: periodos, recibos y desglose | Fiori: *flexible column layout* |
| Color de estado constante | Estados de periodo, incidencia y usuario | Fiori: *semantic colors* |
| Errores juntos | Alta de empleado y de empresa | Evita guardar diez veces para ver diez errores |

### 5. Registro de flujos alternos y de excepción

| ID | Caso de uso | Situación | Respuesta del sistema | Código | Prueba |
|---|---|---|---|---|---|
| FE-02-1 | CU-02 | Correo inexistente o contraseña mala | Mismo mensaje en ambos casos; se cuenta el fallo | `Acceso.entrar` | `test_acceso` |
| FE-02-2 | CU-02 | Cinco fallos | Bloqueo de 15 minutos | `Acceso._sumar_fallo` | `test_acceso` |
| FA-02-1 | CU-02 | Debe cambiar contraseña | Pide la nueva antes de continuar | `Aplicacion.entrar` | Captura 01 |
| FA-20-1 | CU-20 | Pide código para correo inexistente | Respuesta idéntica, no envía nada | `Acceso.solicitar_codigo` | `test_acceso` |
| FE-20-1 | CU-20 | Código incorrecto o usado | Rechaza; tres intentos invalidan el código | `Acceso.restablecer_con_codigo` | `test_acceso` |
| FE-01-1 | CU-01 | RFC no válido o de persona física | Lista todos los errores | `Configuracion.validar_empresa` | `test_configuracion` |
| FE-01-2 | CU-01 | Segunda empresa | Rechaza: una instalación, una empresa | `Configuracion.registrar_empresa` | `test_configuracion` |
| FE-01-3 | CU-01 | CSD con contraseña mala, vencido o de otro RFC | Mensaje específico; no guarda | `cfdi.abrir_csd` | `test_configuracion`, `test_cfdi` |
| FE-22-1 | CU-22 | Puesto bajo el salario mínimo | Rechaza citando el art. 90 LFT | `Configuracion.crear_puesto` | `test_configuracion` |
| FE-22-2 | CU-22 | Turno con más horas que su jornada | Rechaza citando el art. 61 LFT | `Configuracion.crear_turno` | `test_configuracion` |
| FE-17-1 | CU-17 | Correo de usuario repetido | No sobrescribe | `Usuarios.crear` | `test_configuracion` |
| FE-17-2 | CU-17 | Dirección intenta crear un Proveedor | No permitido | `Usuarios.roles` | `test_configuracion` |
| FE-03-1 | CU-03 | Dígito verificador, salario o fechas inválidos | Todos los errores juntos; no guarda | `Empleados.validar` | `test_validaciones` |
| FE-03-2 | CU-03 | RFC, CURP o NSS repetidos | La base rechaza; se muestra la regla | `Empleados.alta` | Restricción `UNIQUE` |
| FA-03-1 | CU-03 | Pago en efectivo | No pide banco ni CLABE | `Empleados._guardar_cuenta` | Captura 14 |
| FE-05-1 | CU-05 | Nóminas intenta cambiar un salario | Rechaza por permiso | `Empleados.cambiar` | Revisión de permisos |
| FA-21-1 | CU-21 | Turno que cruza la medianoche | Una sola jornada | `jornadas_desde_marcas` | `test_checador` |
| FA-21-2 | CU-21 | Gafete leído dos veces | Se ignora la lectura repetida | `jornadas_desde_marcas` | `test_checador` |
| FA-21-3 | CU-21 | Código de otra área | Se ignora y se reporta | `Checador.importar` | `test_checador` |
| FE-10-1 | CU-10 | RH aprueba lo que él capturó | Rechazo de la base | `CHECK revisada_por <> capturada_por` | Restricción |
| FA-11-1 | CU-11 | Recalcular | Reemplaza todo en una transacción | `Nomina.calcular` | `test_ciclo_nomina` |
| FA-11-2 | CU-11 | Descuento que no alcanza | Se difiere y se avisa; la pensión nunca | `_deducciones_por_prelacion` | `test_calculo` |
| FA-11-3 | CU-11 | Horas extra de más | No se pagan; aviso | `_horas_extra` | `test_calculo` |
| FE-11-1 | CU-11 | Periodo ya autorizado | No se recalcula | `Nomina.calcular` | `test_ciclo_nomina` |
| FA-12-1 | CU-12 | Dirección rechaza | Regresa a Nóminas con motivo | `Nomina.rechazar` | `test_ciclo_nomina` |
| FE-12-1 | CU-12 | Nóminas intenta autorizar | Rechazo por permiso | `Nomina.autorizar` | `test_permisos` |
| FA-14-1 | CU-14 | El PAC rechaza un recibo | Guarda el error y sigue con los demás | `Entrega.timbrar` | Revisión de código (los códigos de rechazo se prueban en `test_cfdi`) |
| FE-14-1 | CU-14 | XML alterado después de sellar | El PAC lo detecta (PAC301) | `PacSimulado.timbrar` | `test_cfdi` |
| FE-14-2 | CU-14 | Contraseña del CSD equivocada | No timbra nada | `cfdi.abrir_csd` | `test_cfdi` |
| FE-15-1 | CU-15 | Servidor de correo caído | Recibo timbrado; correo marcado con error | `Entrega._enviar` | Revisión de código |
| FE-18-1 | CU-18 | Intento de reabrir un periodo cerrado | Rechazo de la base, incluso a superusuario | Disparador `validar_transicion_periodo` | `test_ciclo_nomina` |
| FE-19-1 | CU-19 | Pedir recibos de otro trabajador | Imposible: el filtro sale de la sesión | `Nomina.mis_recibos` | `test_permisos` |
| FE-16-1 | CU-16 | Empleado o supervisor ven costos | No se muestran ni se devuelven | `Reportes.indicadores` | `test_permisos` |


## Plan y resultados de pruebas

*21 de octubre de 2026 · Documento RS-NOM-08 · versión 1.0*

### 1. Estrategia

| Nivel | Qué se prueba | Cómo | Herramienta |
|---|---|---|---|
| Unitario | Motor de cálculo, validaciones, checador | Casos hechos **a mano**, con la cuenta escrita en el comentario de cada prueba | pytest |
| Integración | Servicios contra la base real: ciclo de nómina, permisos, configuración, acceso | Base de demostración; cada prueba crea y borra sus propios datos | pytest + PostgreSQL |
| Conformidad fiscal | CFDI 4.0 con nómina 1.2 | Validación contra los XSD oficiales del SAT; sello verificado | lxml + cryptography |
| Interfaz | Que cada pantalla se vea y funcione | Capturas automatizadas de la aplicación real, revisadas a ojo | `capturar_pantallas.py` |
| Instalación | Instalador, ejecutable, conexión y archivos de arranque | Instalación silenciosa y `Raya.exe --diagnostico` | Inno Setup |
| Demostración | El ciclo completo de dos periodos | `demo_ciclo_completo.py`: calcula, autoriza, dispersa, timbra 40 CFDI y cierra | Script |

**Principio.** Las pruebas del motor no se escriben copiando lo que el programa calcula, sino
calculando primero con calculadora a partir de la ley; el programa debe coincidir. Así se
encontró un error real: el descuento de INFONAVIT en "veces UMA" usaba la UMA mensual en lugar
de la diaria (bitácora del proyecto).

### 2. Cómo correrlas

```
python -m pytest pruebas -q
```

Las de integración necesitan la base de demostración (`herramientas\crear_todo.ps1`); si
PostgreSQL no está disponible, se marcan como omitidas en lugar de fallar.

### 3. Resultados

**Última corrida: 73 pruebas, 73 aprobadas, 0 fallidas** (22 de octubre de 2026).

| Archivo | Pruebas | Qué cubre |
|---|---|---|
| `test_calculo.py` | 25 | Vacaciones (art. 76), factor de integración, SBC con piso y tope, ISR mensual y proporcionado, subsidio, horas extra dobles/triples y su exención, cesantía por rango, cuotas IMSS, recibo completo, faltas y premios, salario mínimo sin ISR ni IMSS, neto nunca negativo, INFONAVIT en veces UMA, cuota sindical, aguinaldo completo y proporcional, reparto de PTU y su tope, redondeo |
| `test_validaciones.py` | 5 | Dígito verificador de RFC (con el RFC de pruebas del SAT), CURP, NSS y CLABE |
| `test_checador.py` | 7 | Código del gafete, turno nocturno, lectura doble, jornada sin salida, formato de reloj, lectura de Excel, propuestas de incidencias |
| `test_cfdi.py` | 4 | Cadena original, sello y timbre válidos contra XSD, XML alterado detectado, contraseña del CSD |
| `test_acceso.py` | 5 | Mensaje que no revela correos, bloqueo tras cinco fallos, recuperación con código, código guardado como hash |
| `test_configuracion.py` | 10 | Validación de empresa, una sola empresa, permisos, tabulador y jornada legales, CSD, contraseña temporal, usuarios |
| `test_permisos.py` | 5 | El empleado solo ve lo suyo, costos solo para quien corresponde, separación de funciones |
| `test_ciclo_nomina.py` | 8 | Ciclo semanal completo, rechazo y recálculo, abrir la siguiente semana, aguinaldo de punta a punta (40 CFDI tipo E validados), PTU con exclusiones, quincena, periodo cerrado inmodificable, horas triples |
| `test_datos_en_bd.py` | 4 | Identificadores de prueba válidos, auditoría de altas, bitácora intocable, prestaciones no bajan de la ley |

### 4. Pruebas de demostración y conformidad

| Prueba | Resultado |
|---|---|
| Ciclo completo semana 42 (35 trabajadores) | Calculado, autorizado, dispersado en 6 bancos y efectivo, 35 CFDI timbrados, cerrado |
| Ciclo completo quincena 19 (5 trabajadores) | 5 CFDI timbrados, cerrado |
| Validación de los 40 XML contra cfdv40, nomina12 y TimbreFiscalDigitalv11 | Sin errores |
| XML con el total alterado después de sellar | Rechazado por el PAC simulado (PAC301) |
| Instalación silenciosa y diagnóstico | Conecta a las dos bases, encuentra esquemas del SAT, certificado del PAC y almacén escribible |
| Capturas de las 18 pantallas | Revisadas; se corrigieron botones ocultos, columnas cortadas y textos alineados |

### 5. Matriz de requerimientos "Debe" y su verificación

| Requerimiento | Estado | Verificación |
|---|---|---|
| RF-EMP-01..04 | Cumplido | `test_configuracion`, capturas 11 y 12 |
| RF-EMP-05 | Cumplido | Tablas de parámetros 2026 (inspección) |
| RF-USR-01..07 | Cumplido | `test_acceso`, `test_configuracion`, `test_permisos` |
| RF-EMPL-01..06 | Cumplido | `test_validaciones`, `test_datos_en_bd`, capturas 03, 04 y 14 |
| RF-PAG-01..03 | Cumplido | `_guardar_cuenta`, restricción CLABE-banco, captura 14 |
| RF-PRE-01..04 | Cumplido | `test_datos_en_bd`, `test_calculo` (cuota sindical) |
| RF-INC-01, 03, 04, 06 | Cumplido | `test_checador`, `test_ciclo_nomina`, captura 15 |
| RF-INC-05 | Cumplido (aviso en el cálculo) | `test_horas_de_mas_se_avisan` |
| RF-CAL-01, 03..09, 12 | Cumplido | `test_calculo`, `test_ciclo_nomina` |
| RF-CAL-02 (aguinaldo y PTU en su periodo) | Cumplido | `test_aguinaldo_de_punta_a_punta`, `test_ptu_excluye_a_la_direccion_y_reparte_el_monto` |
| RF-AUT-01..03 | Cumplido | `test_ciclo_nomina`, demostración |
| RF-CFD-01..05 | Cumplido | `test_cfdi`, demostración |
| RF-REC-01..03, 05 | Cumplido | Demostración, `test_acceso` (correo) |
| RF-REP-01 | Cumplido | Captura 08 |
| RNF-01..12 | Cumplido | Ver RS-NOM-05, sección 6, e instalación |


# Parte VI · Operación


## Manual de usuario

*21 de octubre de 2026 · Documento RS-NOM-07 · versión 1.0*

### 1. Antes de empezar

#### 1.1 Qué es Raya

Raya lleva la nómina completa de la empresa: el registro del personal, las incidencias de
asistencia, el cálculo con apego a la ley vigente, la autorización de Dirección, el archivo de
pago para el banco, el comprobante fiscal (CFDI) de cada trabajador y la entrega del recibo por
correo.

#### 1.2 Cómo entrar

Abra **Raya** desde el menú Inicio o el escritorio. Escriba su correo y su contraseña y pulse
**Entrar** (Figura M1). El menú de la izquierda muestra solo las opciones de su rol.

![Figura M1 · Inicio de sesión](capturas/01_inicio_de_sesion.png)

| Situación | Qué hacer |
|---|---|
| Es su primer acceso | El sistema le pide cambiar la contraseña temporal por una propia (10 caracteres o más, con letras y números) |
| Olvidó su contraseña | Pulse **¿Olvidaste tu contraseña?**, pida un código, revise su correo y escriba el código con su contraseña nueva (Figura M2). El código vence en 15 minutos |
| "Demasiados intentos" | Tras cinco intentos fallidos la cuenta se bloquea 15 minutos por seguridad |
| "No hay conexión con PostgreSQL" | Avise a soporte: el servidor de la base de datos no está disponible |

![Figura M2 · Recuperar la contraseña con un código](capturas/10_recuperar_contrasena.png)

#### 1.3 Qué ve cada rol

| Rol | Opciones del menú |
|---|---|
| Proveedor (soporte) | Inicio, Configuración |
| Dirección | Inicio, Empleados, Nómina (autorizar), Reportes, Configuración (usuarios) |
| Recursos Humanos | Inicio, Empleados, Incidencias, Configuración (catálogos) |
| Nóminas | Inicio, Empleados (consulta), Nómina, Reportes |
| Supervisor | Inicio, Incidencias (solo de sus áreas) |
| Finanzas | Inicio, Reportes |
| Empleado | Inicio, Mis recibos |

### 2. Proveedor: puesta en marcha

1. Instale Raya con `Raya-1.0.0-instalador.exe`. Al final puede marcar **Crear las bases de
   datos** en modo **vacía** (instalación real) o **demostración**.
2. Entre con el usuario del Proveedor. En una instalación vacía se abre directo
   **Configuración**.
3. **1 · Empresa**: capture los datos fiscales y pulse **Registrar empresa** (Figura M3).
   Nacen con ella las prestaciones de ley en su mínimo.
4. **2 · Certificado (CSD)**: elija el `.cer` y el `.key` que entregó el SAT, escriba la
   contraseña de la llave y pulse **Comprobar y guardar**. La contraseña no se guarda.
5. **4 · Usuarios**: cree el usuario de Dirección. El sistema muestra una contraseña temporal
   **una sola vez**: entréguela en persona.

![Figura M3 · Configuración: empresa registrada](capturas/11_configuracion_empresa.png)

### 3. Dirección General

#### 3.1 Inicio

Las tarjetas muestran plantilla activa, periodos sin cerrar, incidencias por aprobar,
contratos por vencer y el costo del último periodo (Figura M4).

![Figura M4 · Inicio de Dirección](capturas/02_inicio_direccion.png)

#### 3.2 Autorizar o rechazar una nómina

1. Entre a **Nómina** y elija el periodo marcado **EN_AUTORIZACION**.
2. Revise el resumen (empleados, percepciones, deducciones, neto y costo) y, si quiere, el
   desglose de cualquier recibo (Figura M5).
3. Pulse **Autorizar**. Si algo no cuadra, pulse **Rechazar** y escriba el motivo: el periodo
   regresa a Nóminas.

![Figura M5 · Autorización de Dirección](capturas/07_autorizacion_direccion.png)

#### 3.3 Usuarios

En **Configuración › 4 · Usuarios** puede crear usuarios, restablecer contraseñas (genera una
temporal nueva) y desactivar o reactivar cuentas (Figura M6). Ningún usuario se borra.

![Figura M6 · Administración de usuarios](capturas/13_configuracion_usuarios.png)

### 4. Recursos Humanos

#### 4.1 Catálogos

En **Configuración › 3 · Áreas, puestos y turnos** agregue los centros de costo, los puestos
con su tabulador y los turnos con su horario (Figura M7). El sistema no acepta un tabulador
debajo del salario mínimo ni un turno con más horas de las que permite su jornada.

![Figura M7 · Catálogos](capturas/12_configuracion_catalogos.png)

#### 4.2 Empleados: alta, consulta, cambio y baja

La lista se busca por número, nombre, RFC o área (Figura M8).

![Figura M8 · Lista de empleados](capturas/03_empleados_lista.png)

**Alta.** Pulse **+ Nuevo empleado** y llene las tres secciones:

1. *Datos personales*: nombre, RFC, CURP, NSS, fecha de nacimiento, correo y código postal.
2. *Puesto y contrato*: área, puesto, turno, fecha de ingreso, tipo de contrato, modalidad,
   salario diario y periodicidad de pago.
3. *Forma de pago* (Figura M9): la que eligió el trabajador en el formato FP-01, con banco y
   CLABE si es transferencia, y la referencia del formato como evidencia.

Si hay errores, aparecen todos juntos al pie; corrija y vuelva a guardar.

![Figura M9 · Alta: forma de pago](capturas/14_alta_forma_de_pago.png)

**Cambio.** Seleccione al empleado y pulse **Editar** (Figura M10). Un cambio de salario deja
un renglón nuevo en el historial salarial; la identidad (RFC, CURP, NSS) no se edita.

![Figura M10 · Edición de un empleado](capturas/04_empleado_formulario.png)

**Cambio de forma de pago.** Con el formato nuevo firmado, use **Forma de pago**.

**Baja.** Pulse **Dar de baja** y escriba el motivo del catálogo. La baja es lógica: el
expediente y los recibos se conservan.

#### 4.3 Aprobar incidencias

En **Incidencias** marque **Solo pendientes de aprobar**, seleccione cada una y pulse
**Aprobar** o **Rechazar** con motivo (Figura M11). No puede aprobar una incidencia que usted
mismo capturó.

![Figura M11 · Incidencias](capturas/05_incidencias_rh.png)

### 5. Supervisor

#### 5.1 Registro de asistencia con escáner QR

Cada trabajador tiene un gafete con código QR (**Imprimir gafetes QR** genera la hoja carta
para recortar). El escáner, conectado por USB, escribe el código en el Excel de la entrada.

1. Al final del día o de la semana, en **Incidencias**, pulse **Importar Excel del escáner** y
   elija el archivo (Figura M12). Raya arma las entradas y salidas, incluidos los turnos de
   noche.
2. Pulse **Proponer incidencias de la semana**: el sistema compara el registro contra el turno
   de cada persona y sugiere faltas, retardos y horas extra.
3. Seleccione las que procedan y pulse **Capturar seleccionadas**. Recursos Humanos las
   aprobará.

![Figura M12 · Incidencias y herramientas del checador](capturas/15_incidencias_y_checador.png)

#### 5.2 Capturar una incidencia a mano

Pulse **+ Capturar**, elija al trabajador (solo aparecen los de sus áreas), el tipo, la fecha
y la cantidad. Una incapacidad requiere el folio del IMSS.

### 6. Nóminas

#### 6.1 Abrir el periodo

Pulse **Siguiente semana** o **Siguiente quincena**: Raya abre el periodo que sigue al último
(la semana se paga el sábado; la quincena, su último día). Para el aguinaldo o la PTU pulse
**Aguinaldo o PTU**, elija el tipo, la fecha de pago y, para la PTU, el monto a repartir (el
10 % de la renta gravable de la empresa). Estas nóminas extraordinarias incluyen a todo el
personal, semanal y quincenal, y siguen los mismos pasos: calcular, autorizar, dispersar,
timbrar y cerrar.

#### 6.2 Calcular

1. En **Nómina**, elija el periodo abierto y pulse **Calcular** (Figura M13).
2. Revise los avisos (horas de más, descuentos diferidos) y el desglose de cada recibo: cada
   renglón muestra su fórmula.
3. Si hace falta corregir, ajuste los datos y pulse **Recalcular**.
4. Pulse **Enviar a autorización**.

![Figura M13 · Periodo calculado y desglose de un recibo](capturas/06_nomina_periodo_y_desglose.png)

#### 6.3 Pagar, timbrar y cerrar

1. Con el periodo **AUTORIZADO**, pulse **Dispersar**: se generan los archivos para cada banco
   y el listado de efectivo.
2. Pulse **Timbrar** y escriba la contraseña de la llave del CSD. Cada recibo se sella, se
   timbra, se guarda en PDF y XML y se envía por correo.
3. Si el proveedor de timbrado rechaza algún recibo, corrija el dato y vuelva a timbrar: solo se
   procesan los pendientes.
4. Pulse **Cerrar**. Un periodo cerrado ya no puede modificarse.

### 7. Finanzas

En **Reportes** elija el periodo para ver el costo por centro de costo y pulse **Exportar a
Excel** (Figura M14).

![Figura M14 · Reporte de costo por área](capturas/08_reportes_finanzas.png)

### 8. Empleado

Al entrar ve su último pago (Figura M15). En **Mis recibos** abre el PDF o guarda el XML de
cualquier recibo de los últimos cinco años (Figura M16).

![Figura M15 · Inicio del empleado](capturas/16_inicio_empleado.png)

![Figura M16 · Mis recibos](capturas/17_mis_recibos.png)

### 9. Soporte

| Problema | Solución |
|---|---|
| La aplicación no abre o no se conecta | Ejecute `Raya.exe --diagnostico` desde la carpeta de instalación y envíe a soporte el archivo `%LOCALAPPDATA%\Raya\diagnostico.txt` |
| Cambiar servidor de base de datos, almacén o correo | Editar `%LOCALAPPDATA%\Raya\raya.ini` (menú Inicio › Raya › Configuración) |
| Enviar correos reales | Activar la sección `[correo]` de `raya.ini` con el servidor SMTP y una contraseña de aplicación |
| Respaldo | Copiar la carpeta del almacén y respaldar ambas bases con `pg_dump` |


# Parte VII · Identidad


## Identidad de marca

*21 de octubre de 2026 · v1.0*

> Las dos marcas y todos sus datos son **ficticios**, creados para este proyecto escolar.
> Cualquier parecido con empresas reales es coincidencia. Los RFC tienen formato y dígito
> verificador válidos, pero no están registrados ante el SAT.

### 1. Raya · el producto

![](marca/logo_raya.png){width=55%}

**Historia.** Antes de las computadoras, la nómina de haciendas, minas y talleres se llevaba
en la *lista de raya*: un cuaderno donde, renglón por renglón, se anotaba lo que se le debía a
cada trabajador y se le "rayaba" al pagarle. El nombre recupera esa idea —cada renglón
cuenta y cada pago se marca— con el compromiso que faltó en aquellos tiempos: que el pago
sea **justo y a tiempo**.

| Elemento | Valor |
|---|---|
| Nombre comercial | Raya |
| Empresa | Raya Software, S.A.P.I. de C.V. (ficticia) · RFC **RSO240815HN0** |
| Lema | *Lo justo, a tiempo.* |
| Símbolo | Tres renglones de un recibo y una marca de verificación |
| Color principal | Azul tinta `#1E3A5F` (confianza, documentos oficiales) |
| Acento | Verde pago `#38A169` (pagado, correcto, autorizado) |
| Neutros | Gris texto `#1F2937`, gris línea `#9CA3AF`, fondo `#F5F6F7` |
| Estados en la interfaz | Borrador gris `#6B7280` · En revisión ámbar `#B7791F` · Autorizado verde `#38A169` · Timbrado azul `#1E3A5F` · Error rojo `#C53030` |
| Tipografía | Segoe UI (interfaz y documentos; viene con Windows) |
| Voz | Clara, sin tecnicismos frente al trabajador; precisa y con fundamento legal frente a RH |

### 2. Teocintle Panadería · la empresa cliente

![](marca/logo_teocintle.png){width=60%}

**Historia.** El *teocintle* es la planta silvestre de la que los pueblos de Mesoamérica
domesticaron el maíz hace unos nueve mil años. La panadería nació en 2015 en Puebla con una
idea parecida: tomar lo de siempre —el pan de barrio— y cultivarlo con cuidado. Empezó con un
horno y hoy tiene una planta de producción que trabaja de noche, tres sucursales y su propio
reparto. Hace pan de trigo y de maíz, y vive dos temporadas fuertes: pan de muerto (octubre y
noviembre) y roscas de reyes (enero).

| Elemento | Valor |
|---|---|
| Razón social | Molinos y Hornos Teocintle, S.A. de C.V. |
| RFC | **MHT150312QK8** (constituida el 12 de marzo de 2015) |
| Régimen fiscal | 601 · General de Ley Personas Morales |
| Domicilio fiscal | Puebla, Pue., C.P. 72000 |
| Registro patronal IMSS | E7012345105 (ficticio) · Clase de riesgo II |
| Centros de costo | Planta (producción nocturna), Reparto, Sucursal Centro, Sucursal Angelópolis, Sucursal Cholula, Administración |
| Colores | Tierra horneada `#6B3E26`, maíz `#E0A526`, milpa `#3F6B3A`, crema `#FFF6E5` |
| Tipografía | Georgia (nombre y títulos), Segoe UI (textos) |
| Uso en el sistema | Encabezado del recibo PDF, correo al trabajador y pantalla de inicio de la empresa |

### 3. Reglas de uso

1. El recibo de nómina lleva **la marca del patrón** (Teocintle), no la del software; Raya
   aparece solo como "Generado con Raya" en el pie, como hace cualquier proveedor.
2. Los colores de estado de Raya significan siempre lo mismo en pantallas, reportes y
   correos: el verde nunca se usa para algo que no esté autorizado o pagado.
3. Logotipos en `marca/` en SVG (editable), PNG y PDF.


# Anexos


## Anexo A1 · Diccionario de datos

*Generado automáticamente desde la base de datos · documento RS-NOM-A1*

### Cómo leer este anexo

Cada tabla aparece con sus columnas, el tipo de dato, si es llave primaria (PK) o foránea (FK), si admite nulos y su valor por omisión. Debajo se listan las **reglas que impone la propia base de datos**: verificaciones (`CHECK`), unicidad, relaciones con su verbo y su comportamiento al borrar, índices únicos parciales y disparadores. Que la regla esté en la base y no solo en la aplicación significa que **ningún** programa, ni siquiera una consulta escrita a mano, puede saltársela.

Las áreas aparecen en el **orden en que se llenan**: de lo general (parámetros de ley, la empresa) a lo particular (recibos, comprobantes).

### 1. Área Parámetros

Valores que fija la ley cada año (UMA, salario mínimo, tarifas). Se cargan antes que todo.

| Tabla | Descripción | Columnas |
|---|---|---|
| `cuota_cesantia` | Cuota patronal de cesantía y vejez por rango de SBC (transitorio DOF 16-12-2020) | 5 |
| `cuota_imss` | Cuotas obrero-patronales del IMSS por ramo de seguro (excepto cesantía) | 6 |
| `dia_festivo` | Días de descanso obligatorio (art. 74 LFT) | 3 |
| `parametro_anual` | Valores legales que cambian cada año: salario mínimo, jornada, subsidio | 10 |
| `tarifa_isr` | Tarifa MENSUAL del art. 96 LISR (Anexo 8 RMF); para otros periodos se proporciona | 6 |
| `valor_uma` | Unidad de Medida y Actualización; cambia cada 1 de febrero (INEGI) | 5 |

##### 1.1 `cuota_cesantia`

Cuota patronal de cesantía y vejez por rango de SBC (transitorio DOF 16-12-2020)  
*Renglones en la base de demostración: 8*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `anio` | SMALLINT | PK FK | no |  |  |
| `renglon` | SMALLINT | PK | no |  |  |
| `hasta_veces` | NUMERIC(5,2) |  | sí |  | NULL = "4.01 UMA en adelante" |
| `unidad` | VARCHAR(3) |  | no |  |  |
| `porcentaje_patron` | NUMERIC(7,4) |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (unidad IN ('SM', 'UMA'))`
- Relación «escalona»: `FOREIGN KEY (anio) REFERENCES parametro_anual(anio) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

##### 1.2 `cuota_imss`

Cuotas obrero-patronales del IMSS por ramo de seguro (excepto cesantía)  
*Renglones en la base de demostración: 9*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `anio` | SMALLINT | PK FK | no |  |  |
| `ramo` | VARCHAR(40) | PK | no |  |  |
| `base` | VARCHAR(16) |  | no |  |  |
| `porcentaje_patron` | NUMERIC(7,4) |  | no |  |  |
| `porcentaje_obrero` | NUMERIC(7,4) |  | no |  |  |
| `fundamento` | VARCHAR(80) |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (base IN ('SBC', 'UMA', 'EXCEDENTE_3UMA'))`
- Verificación: `CHECK (porcentaje_obrero >= 0)`
- Verificación: `CHECK (porcentaje_patron >= 0)`
- Relación «fija»: `FOREIGN KEY (anio) REFERENCES parametro_anual(anio) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

##### 1.3 `dia_festivo`

Días de descanso obligatorio (art. 74 LFT)  
*Renglones en la base de demostración: 7*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `fecha` | DATE | PK | no |  |  |
| `descripcion` | VARCHAR(80) |  | no |  |  |
| `fundamento` | VARCHAR(40) |  | no | 'Art. 74 LFT' |  |

##### 1.4 `parametro_anual`

Valores legales que cambian cada año: salario mínimo, jornada, subsidio  
*Renglones en la base de demostración: 1*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `anio` | SMALLINT | PK | no |  |  |
| `salario_minimo_general` | NUMERIC(8,2) |  | no |  |  |
| `salario_minimo_frontera` | NUMERIC(8,2) |  | no |  |  |
| `jornada_maxima_semanal` | SMALLINT |  | no |  |  |
| `horas_extra_dobles_max` | SMALLINT |  | no |  |  |
| `horas_extra_triples_max` | SMALLINT |  | no | 4 |  |
| `subsidio_porcentaje_uma` | NUMERIC(6,3) |  | no |  |  |
| `subsidio_tope_ingreso` | NUMERIC(10,2) |  | no |  |  |
| `tope_sbc_en_umas` | SMALLINT |  | no | 25 |  |
| `fuente` | TEXT |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((anio >= 2020) AND (anio <= 2100))`
- Verificación: `CHECK ((horas_extra_dobles_max >= 9) AND (horas_extra_dobles_max <= 12))`
- Verificación: `CHECK ((jornada_maxima_semanal >= 40) AND (jornada_maxima_semanal <= 48))`
- Verificación: `CHECK (salario_minimo_frontera > 0)`
- Verificación: `CHECK (salario_minimo_general > 0)`

##### 1.5 `tarifa_isr`

Tarifa MENSUAL del art. 96 LISR (Anexo 8 RMF); para otros periodos se proporciona  
*Renglones en la base de demostración: 11*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_tarifa` | INTEGER | PK | no |  |  |
| `anio` | SMALLINT | FK | no |  |  |
| `limite_inferior` | NUMERIC(12,2) |  | no |  |  |
| `limite_superior` | NUMERIC(12,2) |  | sí |  | NULL en el último renglón ("en adelante") |
| `cuota_fija` | NUMERIC(12,2) |  | no |  |  |
| `porcentaje_excedente` | NUMERIC(5,2) |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((limite_superior IS NULL) OR (limite_superior > limite_inferior))`
- Verificación: `CHECK (cuota_fija >= 0)`
- Verificación: `CHECK (limite_inferior >= 0)`
- Verificación: `CHECK ((porcentaje_excedente >= 0) AND (porcentaje_excedente <= 35))`
- Relación «publica»: `FOREIGN KEY (anio) REFERENCES parametro_anual(anio) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (anio, limite_inferior)`

##### 1.6 `valor_uma`

Unidad de Medida y Actualización; cambia cada 1 de febrero (INEGI)  
*Renglones en la base de demostración: 2*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `vigente_desde` | DATE | PK | no |  |  |
| `diaria` | NUMERIC(8,2) |  | no |  |  |
| `mensual` | NUMERIC(10,2) |  | no |  |  |
| `anual` | NUMERIC(12,2) |  | no |  |  |
| `fuente` | TEXT |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (diaria > 0)`

### 2. Área Organización

La empresa y su estructura: áreas, puestos, turnos y su certificado de sello digital.

| Tabla | Descripción | Columnas |
|---|---|---|
| `area` | Área o centro de costo (planta, sucursal, reparto, administración) | 5 |
| `area_supervisor` | Qué supervisor puede capturar incidencias de qué área (N:M área-usuario) | 2 |
| `certificado_csd` | Certificado de Sello Digital de la empresa; la contraseña de la llave NO se guarda | 8 |
| `empresa` | Empresa cliente (el patrón). La app empieza vacía: la da de alta el proveedor | 13 |
| `puesto` | Puesto con su tabulador (rango de salario) y riesgo | 7 |
| `turno` | Turno con horario; el tipo de jornada limita las horas (art. 61 LFT) | 8 |

##### 2.1 `area`

Área o centro de costo (planta, sucursal, reparto, administración)  
*Renglones en la base de demostración: 6*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_area` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `clave` | VARCHAR(10) |  | no |  |  |
| `nombre` | VARCHAR(80) |  | no |  |  |
| `es_centro_costo` | BOOLEAN |  | no | true |  |

**Reglas que impone la base:**

- Relación «organiza»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empresa, clave)`

##### 2.2 `area_supervisor`

Qué supervisor puede capturar incidencias de qué área (N:M área-usuario)  
*Renglones en la base de demostración: 5*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_area` | INTEGER | PK FK | no |  |  |
| `id_usuario` | INTEGER | PK | no |  | usuario de la base nomina_acceso: no puede llevar FK entre bases |

**Reglas que impone la base:**

- Relación «supervisa»: `FOREIGN KEY (id_area) REFERENCES area(id_area) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

##### 2.3 `certificado_csd`

Certificado de Sello Digital de la empresa; la contraseña de la llave NO se guarda  
*Renglones en la base de demostración: 1*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_certificado` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `numero_certificado` | CHAR(20) |  | no |  |  |
| `valido_desde` | TIMESTAMP |  | no |  |  |
| `valido_hasta` | TIMESTAMP |  | no |  |  |
| `id_archivo_cer` | BIGINT | FK | no |  |  |
| `id_archivo_key` | BIGINT | FK | no |  |  |
| `activo` | BOOLEAN |  | no | true |  |

**Reglas que impone la base:**

- Verificación: `CHECK (valido_hasta > valido_desde)`
- Verificación: `CHECK (numero_certificado ~ '^[0-9]{20}$')`
- Relación «guarda .cer»: `FOREIGN KEY (id_archivo_cer) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «firma con»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «guarda .key»: `FOREIGN KEY (id_archivo_key) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_archivo_cer)`
- Único: `UNIQUE (id_archivo_key)`
- Único: `UNIQUE (numero_certificado)`
- Índice único parcial: `btree (id_empresa) WHERE activo`

##### 2.4 `empresa`

Empresa cliente (el patrón). La app empieza vacía: la da de alta el proveedor  
*Renglones en la base de demostración: 1*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_empresa` | INTEGER | PK | no |  |  |
| `rfc` | CHAR(12) |  | no |  |  |
| `razon_social` | VARCHAR(200) |  | no |  |  |
| `nombre_comercial` | VARCHAR(80) |  | sí |  |  |
| `regimen_fiscal` | CHAR(3) |  | no | '601'::bpchar |  |
| `registro_patronal` | CHAR(11) |  | no |  |  |
| `clase_riesgo` | SMALLINT |  | no |  |  |
| `prima_riesgo` | NUMERIC(7,5) |  | no |  | Prima del seguro de riesgos de trabajo en %, la determina la empresa cada año (art. 72 LSS) |
| `entidad_federativa` | CHAR(3) |  | no |  | clave c_Estado del SAT: PUE, CMX, MEX... |
| `codigo_postal` | CHAR(5) |  | no |  |  |
| `zona_salarial` | VARCHAR(8) |  | no | 'GENERAL' |  |
| `tasa_isn` | NUMERIC(4,2) |  | no |  |  |
| `registrada_en` | TIMESTAMP |  | no | now() |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((clase_riesgo >= 1) AND (clase_riesgo <= 5))`
- Verificación: `CHECK (codigo_postal ~ '^[0-9]{5}$')`
- Verificación: `CHECK ((prima_riesgo >= 0.5) AND (prima_riesgo <= 15))`
- Verificación: `CHECK (rfc ~ '^[A-ZÑ&]{3}[0-9]{6}[A-Z0-9]{3}$')`
- Verificación: `CHECK ((tasa_isn >= 0) AND (tasa_isn <= 10))`
- Verificación: `CHECK (zona_salarial IN ('GENERAL', 'FRONTERA'))`
- Único: `UNIQUE (registro_patronal)`
- Único: `UNIQUE (rfc)`

##### 2.5 `puesto`

Puesto con su tabulador (rango de salario) y riesgo  
*Renglones en la base de demostración: 15*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_puesto` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `nombre` | VARCHAR(80) |  | no |  |  |
| `riesgo_puesto` | CHAR(2) |  | no | '02'::bpchar | c_RiesgoPuesto: 01..05, 99 |
| `salario_minimo` | NUMERIC(10,2) |  | no |  |  |
| `salario_maximo` | NUMERIC(10,2) |  | no |  |  |
| `es_direccion` | BOOLEAN |  | no | false | permite prueba de 180 días (art. 39-A) |

**Reglas que impone la base:**

- Verificación: `CHECK (salario_maximo >= salario_minimo)`
- Verificación: `CHECK (salario_minimo > 0)`
- Relación «define»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empresa, nombre)`

##### 2.6 `turno`

Turno con horario; el tipo de jornada limita las horas (art. 61 LFT)  
*Renglones en la base de demostración: 4*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_turno` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `nombre` | VARCHAR(40) |  | no |  |  |
| `tipo_jornada` | CHAR(2) |  | no |  | c_TipoJornada: diurna, nocturna, mixta |
| `hora_entrada` | TIME |  | no |  |  |
| `hora_salida` | TIME |  | no |  |  |
| `horas_diarias` | NUMERIC(3,1) |  | no |  |  |
| `dia_descanso` | SMALLINT |  | no | 0 | 0 = domingo |

**Reglas que impone la base:**

- Verificación: `CHECK (((tipo_jornada = '01') AND (horas_diarias <= 8)) OR ((tipo_jornada = '02') AND (horas_diarias <= 7)) OR ((tipo_jornada = '03') AND (horas_diarias <= 7.5)))`
- Verificación: `CHECK ((dia_descanso >= 0) AND (dia_descanso <= 6))`
- Verificación: `CHECK ((horas_diarias >= 1) AND (horas_diarias <= 8))`
- Verificación: `CHECK (tipo_jornada IN ('01', '02', '03'))`
- Relación «programa»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empresa, nombre)`

### 3. Área Archivos

Referencias a los archivos del almacén en disco (el archivo no vive en la base).

| Tabla | Descripción | Columnas |
|---|---|---|
| `archivo` | Referencia a un archivo del almacén en disco: ruta, tamaño y huella SHA-256 (el archivo NO vive en la base) | 10 |

##### 3.1 `archivo`

Referencia a un archivo del almacén en disco: ruta, tamaño y huella SHA-256 (el archivo NO vive en la base)  
*Renglones en la base de demostración: 515*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_archivo` | BIGINT | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `categoria` | VARCHAR(16) |  | no |  |  |
| `ruta_relativa` | VARCHAR(300) |  | no |  |  |
| `nombre_original` | VARCHAR(200) |  | no |  |  |
| `tipo_mime` | VARCHAR(80) |  | no |  |  |
| `tamano_bytes` | BIGINT |  | no |  |  |
| `sha256` | CHAR(64) |  | no |  |  |
| `creado_en` | TIMESTAMP |  | no | now() |  |
| `creado_por` | INTEGER |  | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (categoria IN ('CFDI_XML', 'RECIBO_PDF', 'EXPEDIENTE', 'CSD', 'DISPERSION', 'CORREO', 'CHECADOR', 'LOGO'))`
- Verificación: `CHECK (sha256 ~ '^[0-9a-f]{64}$')`
- Verificación: `CHECK (tamano_bytes >= 0)`
- Relación «almacena»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (ruta_relativa)`

### 4. Área Personal

El trabajador, su contrato, su historial salarial, su forma de pago y sus créditos.

| Tabla | Descripción | Columnas |
|---|---|---|
| `banco` | Catálogo c_Banco del SAT | 3 |
| `contrato` | Contrato laboral (art. 35 LFT) con su tipo SAT, modalidad y salario pactado | 13 |
| `credito` | Descuento recurrente: INFONAVIT, FONACOT, préstamo, pensión alimenticia o daño a cobrar | 11 |
| `cuenta_pago` | Forma de pago que ELIGIÓ el trabajador, con evidencia de su consentimiento (art. 101 LFT) | 9 |
| `documento` | Expediente: qué documento es; el archivo está en el almacén (1:1 con archivo) | 4 |
| `empleado` | Trabajador; nunca se borra, se da de baja (baja lógica) | 25 |
| `historial_salario` | Cada cambio de salario es un renglón nuevo: nunca se sobrescribe | 7 |

##### 4.1 `banco`

Catálogo c_Banco del SAT  
*Renglones en la base de demostración: 103*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `clave` | CHAR(3) | PK | no |  |  |
| `nombre_corto` | VARCHAR(40) |  | no |  |  |
| `razon_social` | VARCHAR(200) |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (clave ~ '^[0-9]{3}$')`

##### 4.2 `contrato`

Contrato laboral (art. 35 LFT) con su tipo SAT, modalidad y salario pactado  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_contrato` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `tipo_contrato` | CHAR(2) |  | no |  |  |
| `modalidad` | VARCHAR(20) |  | no | 'NINGUNA' |  |
| `fecha_inicio` | DATE |  | no |  |  |
| `fecha_fin` | DATE |  | sí |  |  |
| `fin_modalidad` | DATE |  | sí |  |  |
| `salario_diario` | NUMERIC(10,2) |  | no |  |  |
| `periodicidad_pago` | CHAR(2) |  | no |  | semanal, quincenal |
| `tipo_regimen` | CHAR(2) |  | no | '02'::bpchar |  |
| `sindicalizado` | BOOLEAN |  | no | false |  |
| `vigente` | BOOLEAN |  | no | true |  |
| `id_archivo_firmado` | BIGINT | FK | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((tipo_contrato <> ALL (ARRAY['02', '03', '04'])) OR (fecha_fin IS NOT NULL))`
- Verificación: `CHECK ((fecha_fin IS NULL) OR (fecha_fin > fecha_inicio))`
- Verificación: `CHECK ((modalidad = 'NINGUNA') = (fin_modalidad IS NULL))`
- Verificación: `CHECK ((fin_modalidad IS NULL) OR (fin_modalidad <= (fecha_inicio + 180)))`
- Verificación: `CHECK (modalidad IN ('NINGUNA', 'PRUEBA', 'CAPACITACION_INICIAL'))`
- Verificación: `CHECK (periodicidad_pago IN ('02', '04'))`
- Verificación: `CHECK (salario_diario > 0)`
- Verificación: `CHECK (tipo_contrato IN ('01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '99'))`
- Relación «digitaliza»: `FOREIGN KEY (id_archivo_firmado) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «firma»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Índice único parcial: `btree (id_empleado) WHERE vigente`
- Disparador `tg_auditoria_contrato` → función `registrar_auditoria()`

##### 4.3 `credito`

Descuento recurrente: INFONAVIT, FONACOT, préstamo, pensión alimenticia o daño a cobrar  
*Renglones en la base de demostración: 7*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_credito` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `tipo` | VARCHAR(20) |  | no |  |  |
| `numero_credito` | VARCHAR(60) |  | sí |  | número de crédito u oficio del juzgado |
| `forma_descuento` | VARCHAR(10) |  | no |  |  |
| `valor` | NUMERIC(10,4) |  | no |  |  |
| `monto_total` | NUMERIC(12,2) |  | sí |  |  |
| `saldo` | NUMERIC(12,2) |  | sí |  |  |
| `fecha_inicio` | DATE |  | no |  |  |
| `fecha_fin` | DATE |  | sí |  |  |
| `activo` | BOOLEAN |  | no | true |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((tipo <> ALL ((ARRAY['PRESTAMO_EMPRESA', 'DANO']))) OR ((monto_total IS NOT NULL) AND (saldo IS NOT NULL)))`
- Verificación: `CHECK (forma_descuento IN ('PORCENTAJE', 'CUOTA_FIJA', 'VECES_UMA'))`
- Verificación: `CHECK (saldo >= 0)`
- Verificación: `CHECK (tipo IN ('INFONAVIT', 'FONACOT', 'PRESTAMO_EMPRESA', 'PENSION_ALIMENTICIA', 'DANO'))`
- Verificación: `CHECK (valor > 0)`
- Relación «adeuda»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Disparador `tg_auditoria_credito` → función `registrar_auditoria()`

##### 4.4 `cuenta_pago`

Forma de pago que ELIGIÓ el trabajador, con evidencia de su consentimiento (art. 101 LFT)  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_cuenta` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `metodo` | VARCHAR(13) |  | no |  |  |
| `clave_banco` | CHAR(3) | FK | sí |  |  |
| `clabe` | CHAR(18) |  | sí |  |  |
| `titular` | VARCHAR(160) |  | no |  |  |
| `fecha_consentimiento` | TIMESTAMP |  | no |  |  |
| `evidencia_consentimiento` | TEXT |  | no |  |  |
| `activa` | BOOLEAN |  | no | true |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((metodo <> 'TRANSFERENCIA') OR ((clave_banco IS NOT NULL) AND (clabe IS NOT NULL) AND ("left"(clabe, 3) = clave_banco)))`
- Verificación: `CHECK (clabe ~ '^[0-9]{18}$')`
- Verificación: `CHECK (metodo IN ('TRANSFERENCIA', 'EFECTIVO', 'CHEQUE'))`
- Relación «deposita en»: `FOREIGN KEY (clave_banco) REFERENCES banco(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «elige»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Índice único parcial: `btree (id_empleado) WHERE activa`
- Disparador `tg_auditoria_cuenta` → función `registrar_auditoria()`

##### 4.5 `documento`

Expediente: qué documento es; el archivo está en el almacén (1:1 con archivo)  
*Renglones en la base de demostración: 0*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_documento` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `tipo` | VARCHAR(24) |  | no |  |  |
| `id_archivo` | BIGINT | FK | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (tipo IN ('INE', 'COMPROBANTE_DOMICILIO', 'ACTA_NACIMIENTO', 'CONSTANCIA_FISCAL', 'CONTRATO_FIRMADO', 'OTRO'))`
- Relación «se guarda en»: `FOREIGN KEY (id_archivo) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «integra»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_archivo)`

##### 4.6 `empleado`

Trabajador; nunca se borra, se da de baja (baja lógica)  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_empleado` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `numero_empleado` | VARCHAR(10) |  | no |  |  |
| `nombre` | VARCHAR(60) |  | no |  |  |
| `primer_apellido` | VARCHAR(60) |  | no |  |  |
| `segundo_apellido` | VARCHAR(60) |  | sí |  |  |
| `rfc` | CHAR(13) |  | no |  |  |
| `curp` | CHAR(18) |  | no |  |  |
| `nss` | CHAR(11) |  | no |  |  |
| `fecha_nacimiento` | DATE |  | no |  |  |
| `sexo` | CHAR(1) |  | no |  |  |
| `correo` | VARCHAR(120) |  | no |  |  |
| `telefono` | VARCHAR(15) |  | sí |  |  |
| `codigo_postal` | CHAR(5) |  | no |  |  |
| `domicilio` | VARCHAR(200) |  | sí |  |  |
| `estado_civil` | VARCHAR(12) |  | sí |  |  |
| `contacto_emergencia` | VARCHAR(120) |  | sí |  |  |
| `fecha_ingreso` | DATE |  | no |  |  |
| `estatus` | VARCHAR(6) |  | no | 'ACTIVO' |  |
| `fecha_baja` | DATE |  | sí |  |  |
| `motivo_baja` | VARCHAR(30) |  | sí |  |  |
| `id_area` | INTEGER | FK | no |  |  |
| `id_puesto` | INTEGER | FK | no |  |  |
| `id_turno` | INTEGER | FK | no |  |  |
| `id_jefe` | INTEGER | FK | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((estatus = 'BAJA') = (fecha_baja IS NOT NULL))`
- Verificación: `CHECK ((fecha_baja IS NULL) OR (fecha_baja >= fecha_ingreso))`
- Verificación: `CHECK ((id_jefe IS NULL) OR (id_jefe <> id_empleado))`
- Verificación: `CHECK (fecha_ingreso >= (fecha_nacimiento + '15 years'))`
- Verificación: `CHECK (codigo_postal ~ '^[0-9]{5}$')`
- Verificación: `CHECK (correo ~~ '%_@_%.__%')`
- Verificación: `CHECK (curp ~ '^[A-Z]{4}[0-9]{6}[HMX][A-Z]{5}[A-Z0-9][0-9]$')`
- Verificación: `CHECK (estado_civil IN ('SOLTERO', 'CASADO', 'UNION_LIBRE', 'DIVORCIADO', 'VIUDO'))`
- Verificación: `CHECK (estatus IN ('ACTIVO', 'BAJA'))`
- Verificación: `CHECK (motivo_baja IN ('RENUNCIA', 'TERMINO_CONTRATO', 'DESPIDO_JUSTIFICADO', 'DESPIDO_INJUSTIFICADO', 'DEFUNCION', 'JUBILACION', 'NO_ACREDITO_PRUEBA'))`
- Verificación: `CHECK (nss ~ '^[0-9]{11}$')`
- Verificación: `CHECK (rfc ~ '^[A-ZÑ&]{4}[0-9]{6}[A-Z0-9]{3}$')`
- Verificación: `CHECK (sexo IN ('H', 'M', 'X'))`
- Relación «adscribe»: `FOREIGN KEY (id_area) REFERENCES area(id_area) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «emplea»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «es jefe de»: `FOREIGN KEY (id_jefe) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «ocupa»: `FOREIGN KEY (id_puesto) REFERENCES puesto(id_puesto) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «cubre»: `FOREIGN KEY (id_turno) REFERENCES turno(id_turno) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (curp)`
- Único: `UNIQUE (nss)`
- Único: `UNIQUE (rfc)`
- Único: `UNIQUE (id_empresa, numero_empleado)`
- Disparador `tg_auditoria_empleado` → función `registrar_auditoria()`

##### 4.7 `historial_salario`

Cada cambio de salario es un renglón nuevo: nunca se sobrescribe  
*Renglones en la base de demostración: 71*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_historial` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `vigente_desde` | DATE |  | no |  |  |
| `salario_diario` | NUMERIC(10,2) |  | no |  |  |
| `sdi` | NUMERIC(10,2) |  | no |  |  |
| `motivo` | VARCHAR(40) |  | no |  |  |
| `registrado_por` | INTEGER |  | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (sdi >= salario_diario)`
- Verificación: `CHECK (salario_diario > 0)`
- Relación «percibe»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empleado, vigente_desde)`
- Disparador `tg_auditoria_salario` → función `registrar_auditoria()`

### 5. Área Prestaciones

La política de prestaciones de la empresa y sus excepciones por puesto y por empleado.

| Tabla | Descripción | Columnas |
|---|---|---|
| `prestacion` | Política de prestaciones de la empresa: las de ley no pueden bajar del mínimo | 8 |
| `prestacion_empleado` | N:M prestación-empleado: excepción individual (gana sobre la del puesto) | 4 |
| `prestacion_puesto` | N:M prestación-puesto: valor distinto al de la política para un puesto | 3 |

##### 5.1 `prestacion`

Política de prestaciones de la empresa: las de ley no pueden bajar del mínimo  
*Renglones en la base de demostración: 9*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_prestacion` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `clave` | VARCHAR(20) |  | no |  |  |
| `nombre` | VARCHAR(80) |  | no |  |  |
| `unidad` | VARCHAR(10) |  | no |  |  |
| `valor_empresa` | NUMERIC(10,2) |  | no |  |  |
| `minimo_de_ley` | NUMERIC(10,2) |  | sí |  | NULL = no es de ley |
| `clave_concepto` | VARCHAR(20) | FK | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((minimo_de_ley IS NULL) OR (valor_empresa >= minimo_de_ley))`
- Verificación: `CHECK (unidad IN ('DIAS', 'PORCENTAJE', 'MONTO'))`
- Verificación: `CHECK (valor_empresa >= 0)`
- Relación «se paga como»: `FOREIGN KEY (clave_concepto) REFERENCES concepto(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «otorga»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empresa, clave)`
- Disparador `tg_auditoria_prestacion` → función `registrar_auditoria()`

##### 5.2 `prestacion_empleado`

N:M prestación-empleado: excepción individual (gana sobre la del puesto)  
*Renglones en la base de demostración: 1*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_prestacion` | INTEGER | PK FK | no |  |  |
| `id_empleado` | INTEGER | PK FK | no |  |  |
| `valor` | NUMERIC(10,2) |  | no |  |  |
| `vigente_desde` | DATE |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (valor >= 0)`
- Relación «goza»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «se personaliza en»: `FOREIGN KEY (id_prestacion) REFERENCES prestacion(id_prestacion) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

##### 5.3 `prestacion_puesto`

N:M prestación-puesto: valor distinto al de la política para un puesto  
*Renglones en la base de demostración: 7*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_prestacion` | INTEGER | PK FK | no |  |  |
| `id_puesto` | INTEGER | PK FK | no |  |  |
| `valor` | NUMERIC(10,2) |  | no |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (valor >= 0)`
- Relación «se ajusta en»: `FOREIGN KEY (id_prestacion) REFERENCES prestacion(id_prestacion) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «recibe»: `FOREIGN KEY (id_puesto) REFERENCES puesto(id_puesto) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

### 6. Área Asistencia

El registro electrónico de jornada y las incidencias que cambian el pago.

| Tabla | Descripción | Columnas |
|---|---|---|
| `incidencia` | Hecho del periodo que cambia el pago; la captura el supervisor y la aprueba RH | 15 |
| `registro_jornada` | Registro electrónico de entrada y salida (art. 132-XXXIV LFT, obligatorio desde 2027) | 6 |
| `tipo_incidencia` | Catálogo de incidencias y su efecto en el pago | 5 |

##### 6.1 `incidencia`

Hecho del periodo que cambia el pago; la captura el supervisor y la aprueba RH  
*Renglones en la base de demostración: 19*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_incidencia` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `clave_tipo` | VARCHAR(20) | FK | no |  |  |
| `fecha` | DATE |  | no |  |  |
| `cantidad` | NUMERIC(6,2) |  | no |  |  |
| `monto` | NUMERIC(10,2) |  | sí |  |  |
| `folio_imss` | VARCHAR(12) |  | sí |  |  |
| `tipo_incapacidad` | CHAR(2) |  | sí |  |  |
| `descripcion` | VARCHAR(300) |  | sí |  |  |
| `estado` | VARCHAR(9) |  | no | 'CAPTURADA' |  |
| `capturada_por` | INTEGER |  | no |  |  |
| `capturada_en` | TIMESTAMP |  | no | now() |  |
| `revisada_por` | INTEGER |  | sí |  |  |
| `comentario` | VARCHAR(300) |  | sí |  |  |
| `id_periodo` | INTEGER | FK | sí |  | en qué nómina se aplicó |

**Reglas que impone la base:**

- Verificación: `CHECK (cantidad > 0)`
- Verificación: `CHECK ((estado = 'CAPTURADA') = (revisada_por IS NULL))`
- Verificación: `CHECK ((estado <> 'RECHAZADA') OR (comentario IS NOT NULL))`
- Verificación: `CHECK ((revisada_por IS NULL) OR (revisada_por <> capturada_por))`
- Verificación: `CHECK (estado IN ('CAPTURADA', 'APROBADA', 'RECHAZADA'))`
- Verificación: `CHECK (monto >= 0)`
- Verificación: `CHECK (tipo_incapacidad IN ('01', '02', '03', '04'))`
- Relación «presenta»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «se aplica en»: `FOREIGN KEY (id_periodo) REFERENCES periodo(id_periodo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «clasifica»: `FOREIGN KEY (clave_tipo) REFERENCES tipo_incidencia(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

##### 6.2 `registro_jornada`

Registro electrónico de entrada y salida (art. 132-XXXIV LFT, obligatorio desde 2027)  
*Renglones en la base de demostración: 206*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_registro` | BIGINT | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `fecha` | DATE |  | no |  |  |
| `entrada` | TIMESTAMP |  | no |  |  |
| `salida` | TIMESTAMP |  | sí |  |  |
| `origen` | VARCHAR(8) |  | no | 'CHECADOR' |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((salida IS NULL) OR (salida > entrada))`
- Verificación: `CHECK ((salida IS NULL) OR ((salida - entrada) <= '16:00:00'))`
- Verificación: `CHECK (origen IN ('CHECADOR', 'MANUAL'))`
- Relación «checa»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empleado, entrada)`

##### 6.3 `tipo_incidencia`

Catálogo de incidencias y su efecto en el pago  
*Renglones en la base de demostración: 11*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `clave` | VARCHAR(20) | PK | no |  |  |
| `nombre` | VARCHAR(60) |  | no |  |  |
| `efecto` | VARCHAR(14) |  | no |  |  |
| `unidad` | VARCHAR(5) |  | no |  |  |
| `requiere_folio` | BOOLEAN |  | no | false |  |

**Reglas que impone la base:**

- Verificación: `CHECK (efecto IN ('DESCUENTA_DIA', 'PAGA_ADICIONAL', 'INFORMATIVA', 'COBRO'))`
- Verificación: `CHECK (unidad IN ('DIAS', 'HORAS', 'PESOS', 'VECES'))`

### 7. Área Nómina

Periodos, recibos y sus conceptos, y la dispersión bancaria.

| Tabla | Descripción | Columnas |
|---|---|---|
| `concepto` | Catálogo de conceptos del recibo con su clave del SAT; PATRONAL = costo que no ve el trabajador | 5 |
| `dispersion` | Archivo de pago para un banco (o listado de efectivo) de un periodo | 7 |
| `periodo` | Periodo de pago; su estado sigue la máquina de estados del diagrama de estados | 17 |
| `recibo` | Entidad asociativa periodo-empleado: lo que se le paga a un trabajador en un periodo | 13 |
| `recibo_concepto` | N:M recibo-concepto: cada renglón del recibo con su parte gravada, exenta y su fórmula | 6 |

##### 7.1 `concepto`

Catálogo de conceptos del recibo con su clave del SAT; PATRONAL = costo que no ve el trabajador  
*Renglones en la base de demostración: 29*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `clave` | VARCHAR(20) | PK | no |  |  |
| `nombre` | VARCHAR(80) |  | no |  |  |
| `tipo` | VARCHAR(10) |  | no |  |  |
| `clave_sat` | CHAR(3) |  | sí |  | c_TipoPercepcion / c_TipoDeduccion / c_TipoOtroPago |
| `orden_prelacion` | SMALLINT |  | sí |  | solo deducciones: quién cobra primero |

**Reglas que impone la base:**

- Verificación: `CHECK ((tipo = 'PATRONAL') OR (clave_sat IS NOT NULL))`
- Verificación: `CHECK ((tipo = 'DEDUCCION') = (orden_prelacion IS NOT NULL))`
- Verificación: `CHECK (tipo IN ('PERCEPCION', 'DEDUCCION', 'OTRO_PAGO', 'PATRONAL'))`

##### 7.2 `dispersion`

Archivo de pago para un banco (o listado de efectivo) de un periodo  
*Renglones en la base de demostración: 12*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_dispersion` | INTEGER | PK | no |  |  |
| `id_periodo` | INTEGER | FK | no |  |  |
| `clave_banco` | CHAR(3) | FK | sí |  | NULL = listado de pago en efectivo |
| `numero_registros` | INTEGER |  | no |  |  |
| `importe_total` | NUMERIC(14,2) |  | no |  |  |
| `id_archivo` | BIGINT | FK | no |  |  |
| `generada_en` | TIMESTAMP |  | no | now() |  |

**Reglas que impone la base:**

- Verificación: `CHECK (importe_total > 0)`
- Verificación: `CHECK (numero_registros > 0)`
- Relación «se guarda en»: `FOREIGN KEY (id_archivo) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «se envía a»: `FOREIGN KEY (clave_banco) REFERENCES banco(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «paga con»: `FOREIGN KEY (id_periodo) REFERENCES periodo(id_periodo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_archivo)`
- Único: `UNIQUE (id_periodo, clave_banco)`

##### 7.3 `periodo`

Periodo de pago; su estado sigue la máquina de estados del diagrama de estados  
*Renglones en la base de demostración: 3*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_periodo` | INTEGER | PK | no |  |  |
| `id_empresa` | INTEGER | FK | no |  |  |
| `tipo_nomina` | CHAR(1) |  | no | 'O'::bpchar |  |
| `clase_extraordinaria` | VARCHAR(10) |  | sí |  |  |
| `monto_ptu` | NUMERIC(14,2) |  | sí |  | lo que la empresa reparte (10 % de su utilidad) |
| `periodicidad_pago` | CHAR(2) |  | no |  | 99 = otra |
| `anio` | SMALLINT | FK | no |  |  |
| `numero` | SMALLINT |  | no |  |  |
| `fecha_inicio` | DATE |  | no |  |  |
| `fecha_fin` | DATE |  | no |  |  |
| `fecha_pago` | DATE |  | no |  |  |
| `dias_pago` | NUMERIC(5,1) |  | no |  |  |
| `estado` | VARCHAR(16) |  | no | 'ABIERTO' |  |
| `autorizado_por` | INTEGER |  | sí |  |  |
| `autorizado_en` | TIMESTAMP |  | sí |  |  |
| `motivo_rechazo` | VARCHAR(300) |  | sí |  |  |
| `calculado_con` | VARCHAR(200) |  | sí |  | RNF-11: versión del motor y parámetros usados |

**Reglas que impone la base:**

- Verificación: `CHECK (fecha_fin >= fecha_inicio)`
- Verificación: `CHECK (estado IN ('AUTORIZADO', 'PAGADO', 'TIMBRADO', 'CERRADO') = (autorizado_en IS NOT NULL))`
- Verificación: `CHECK ((tipo_nomina = 'O') = (clase_extraordinaria IS NULL))`
- Verificación: `CHECK ((tipo_nomina = 'E') = (periodicidad_pago = '99'))`
- Verificación: `CHECK ((tipo_nomina = 'E') OR dias_pago IN (7, 15))`
- Verificación: `CHECK ((clase_extraordinaria = 'PTU') = (monto_ptu IS NOT NULL))`
- Verificación: `CHECK (clase_extraordinaria IN ('AGUINALDO', 'PTU'))`
- Verificación: `CHECK (dias_pago > 0)`
- Verificación: `CHECK (estado IN ('ABIERTO', 'CALCULADO', 'EN_AUTORIZACION', 'RECHAZADO', 'AUTORIZADO', 'PAGADO', 'TIMBRADO', 'CERRADO'))`
- Verificación: `CHECK (monto_ptu > 0)`
- Verificación: `CHECK ((numero >= 1) AND (numero <= 53))`
- Verificación: `CHECK (periodicidad_pago IN ('02', '04', '99'))`
- Verificación: `CHECK (tipo_nomina IN ('O', 'E'))`
- Relación «abre»: `FOREIGN KEY (id_empresa) REFERENCES empresa(id_empresa) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «se calcula con»: `FOREIGN KEY (anio) REFERENCES parametro_anual(anio) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_empresa, periodicidad_pago, anio, numero)`
- Disparador `tg_auditoria_periodo` → función `registrar_auditoria()`
- Disparador `tg_transicion_periodo` → función `validar_transicion_periodo()`

##### 7.4 `recibo`

Entidad asociativa periodo-empleado: lo que se le paga a un trabajador en un periodo  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_recibo` | INTEGER | PK | no |  |  |
| `id_periodo` | INTEGER | FK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `dias_pagados` | NUMERIC(4,1) |  | no |  |  |
| `salario_diario` | NUMERIC(10,2) |  | no |  |  |
| `sdi` | NUMERIC(10,2) |  | no |  |  |
| `sbc` | NUMERIC(10,2) |  | no |  |  |
| `total_percepciones` | NUMERIC(12,2) |  | no |  |  |
| `total_deducciones` | NUMERIC(12,2) |  | no |  |  |
| `total_otros_pagos` | NUMERIC(12,2) |  | no | 0 |  |
| `neto` | NUMERIC(12,2) |  | no |  | RN-16: nunca negativo |
| `costo_patronal` | NUMERIC(12,2) |  | no |  |  |
| `calculado_en` | TIMESTAMP |  | no | now() |  |

**Reglas que impone la base:**

- Verificación: `CHECK (neto = ((total_percepciones + total_otros_pagos) - total_deducciones))`
- Verificación: `CHECK (costo_patronal >= 0)`
- Verificación: `CHECK (dias_pagados >= 0)`
- Verificación: `CHECK (neto >= 0)`
- Verificación: `CHECK (total_deducciones >= 0)`
- Verificación: `CHECK (total_percepciones >= 0)`
- Relación «cobra»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «incluye»: `FOREIGN KEY (id_periodo) REFERENCES periodo(id_periodo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_periodo, id_empleado)`
- Disparador `tg_recibo_periodo_cerrado` → función `proteger_periodo_cerrado()`

##### 7.5 `recibo_concepto`

N:M recibo-concepto: cada renglón del recibo con su parte gravada, exenta y su fórmula  
*Renglones en la base de demostración: 475*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_recibo` | INTEGER | PK FK | no |  |  |
| `clave_concepto` | VARCHAR(20) | PK FK | no |  |  |
| `importe_gravado` | NUMERIC(12,2) |  | no | 0 |  |
| `importe_exento` | NUMERIC(12,2) |  | no | 0 |  |
| `cantidad` | NUMERIC(8,2) |  | sí |  |  |
| `detalle` | TEXT |  | no |  | la fórmula con números: trazabilidad del cálculo (RF-CAL-09) |

**Reglas que impone la base:**

- Verificación: `CHECK (importe_exento >= 0)`
- Verificación: `CHECK (importe_gravado >= 0)`
- Relación «aparece en»: `FOREIGN KEY (clave_concepto) REFERENCES concepto(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «desglosa»: `FOREIGN KEY (id_recibo) REFERENCES recibo(id_recibo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

### 8. Área Fiscal

Los comprobantes fiscales (CFDI) y los correos enviados al trabajador.

| Tabla | Descripción | Columnas |
|---|---|---|
| `cfdi` | Comprobante fiscal del recibo; 1:1 con su XML y su PDF en el almacén | 16 |
| `correo` | Correo enviado al trabajador (con su copia .eml en el almacén) | 11 |

##### 8.1 `cfdi`

Comprobante fiscal del recibo; 1:1 con su XML y su PDF en el almacén  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_cfdi` | INTEGER | PK | no |  |  |
| `id_recibo` | INTEGER | FK | no |  |  |
| `serie` | VARCHAR(10) |  | no | 'NOM' |  |
| `folio` | INTEGER |  | no |  |  |
| `uuid` | UUID |  | sí |  |  |
| `fecha_emision` | TIMESTAMP |  | no |  |  |
| `fecha_timbrado` | TIMESTAMP |  | sí |  |  |
| `numero_certificado` | CHAR(20) |  | no |  |  |
| `numero_certificado_sat` | CHAR(20) |  | sí |  |  |
| `estado` | VARCHAR(10) |  | no |  |  |
| `codigo_error` | VARCHAR(10) |  | sí |  |  |
| `mensaje_error` | VARCHAR(400) |  | sí |  |  |
| `motivo_cancelacion` | CHAR(2) |  | sí |  |  |
| `id_cfdi_sustituto` | INTEGER | FK | sí |  |  |
| `id_archivo_xml` | BIGINT | FK | sí |  |  |
| `id_archivo_pdf` | BIGINT | FK | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (estado IN ('TIMBRADO', 'CANCELADO') = (uuid IS NOT NULL))`
- Verificación: `CHECK ((estado = 'RECHAZADO') = (codigo_error IS NOT NULL))`
- Verificación: `CHECK ((estado = 'CANCELADO') = (motivo_cancelacion IS NOT NULL))`
- Verificación: `CHECK ((motivo_cancelacion IS DISTINCT FROM '01') OR (id_cfdi_sustituto IS NOT NULL))`
- Verificación: `CHECK (estado IN ('SELLADO', 'TIMBRADO', 'RECHAZADO', 'CANCELADO'))`
- Verificación: `CHECK (motivo_cancelacion IN ('01', '02', '03', '04'))`
- Relación «se imprime en»: `FOREIGN KEY (id_archivo_pdf) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «ampara»: `FOREIGN KEY (id_recibo) REFERENCES recibo(id_recibo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «sustituye a»: `FOREIGN KEY (id_cfdi_sustituto) REFERENCES cfdi(id_cfdi) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «se guarda en»: `FOREIGN KEY (id_archivo_xml) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_archivo_pdf)`
- Único: `UNIQUE (id_archivo_xml)`
- Único: `UNIQUE (id_cfdi_sustituto)`
- Único: `UNIQUE (uuid)`
- Único: `UNIQUE (serie, folio)`
- Índice único parcial: `btree (id_recibo) WHERE ((estado)::text = ANY ((ARRAY['SELLADO'::character varying, 'TIMBRADO'::character varying])::text[]))`

##### 8.2 `correo`

Correo enviado al trabajador (con su copia .eml en el almacén)  
*Renglones en la base de demostración: 40*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_correo` | INTEGER | PK | no |  |  |
| `id_empleado` | INTEGER | FK | no |  |  |
| `id_cfdi` | INTEGER | FK | sí |  | NULL = correo que no lleva recibo (forma de pago) |
| `proposito` | VARCHAR(16) |  | no |  |  |
| `destinatario` | VARCHAR(120) |  | no |  |  |
| `asunto` | VARCHAR(200) |  | no |  |  |
| `enviado_en` | TIMESTAMP |  | no | now() |  |
| `estado` | VARCHAR(7) |  | no |  |  |
| `modo` | VARCHAR(6) |  | no | 'PRUEBA' |  |
| `entregado_a` | VARCHAR(120) |  | sí |  | a dónde llegó de verdad (puede estar redirigido) |
| `id_archivo_eml` | BIGINT | FK | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK ((proposito <> 'RECIBO') OR (id_cfdi IS NOT NULL))`
- Verificación: `CHECK (estado IN ('ENVIADO', 'ERROR'))`
- Verificación: `CHECK (modo IN ('REAL', 'PRUEBA'))`
- Verificación: `CHECK (proposito IN ('RECIBO', 'AVISO'))`
- Relación «se guarda en»: `FOREIGN KEY (id_archivo_eml) REFERENCES archivo(id_archivo) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «entrega»: `FOREIGN KEY (id_cfdi) REFERENCES cfdi(id_cfdi) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «notifica a»: `FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (id_archivo_eml)`

### 9. Área Auditoría

La bitácora de cambios que escriben los disparadores.

| Tabla | Descripción | Columnas |
|---|---|---|
| `bitacora_auditoria` | Quién cambió qué y cuándo en las tablas sensibles; la llenan triggers | 10 |

##### 9.1 `bitacora_auditoria`

Quién cambió qué y cuándo en las tablas sensibles; la llenan triggers  
*Renglones en la base de demostración: 322*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_bitacora` | BIGINT | PK | no |  |  |
| `tabla` | VARCHAR(40) |  | no |  |  |
| `id_registro` | VARCHAR(40) |  | no |  |  |
| `accion` | VARCHAR(6) |  | no |  |  |
| `campos_cambiados` | TEXT[] |  | sí |  |  |
| `antes` | JSONB |  | sí |  |  |
| `despues` | JSONB |  | sí |  |  |
| `id_usuario_app` | INTEGER |  | sí |  |  |
| `usuario_bd` | VARCHAR(63) |  | no | SESSION_USER |  |
| `fecha` | TIMESTAMP |  | no | now() |  |

**Reglas que impone la base:**

- Verificación: `CHECK (accion IN ('ALTA', 'CAMBIO', 'BAJA'))`

### 10. Área Acceso

Base aparte nomina_acceso: usuarios, roles, permisos y bitácora de accesos.

| Tabla | Descripción | Columnas |
|---|---|---|
| `codigo_recuperacion` | Código de un solo uso para restablecer la contraseña (solo su hash) | 7 |
| `intento_acceso` | Bitácora de cada intento de entrar, bueno o malo | 6 |
| `permiso` | Acción que se puede hacer en el sistema | 3 |
| `rol` | Rol de trabajo; agrupa permisos | 3 |
| `rol_permiso` | N:M rol-permiso | 2 |
| `usuario` | Persona que entra al sistema; solo se guarda el hash de su contraseña | 13 |

##### 10.1 `codigo_recuperacion`

Código de un solo uso para restablecer la contraseña (solo su hash)  
*Renglones en la base de demostración: 0*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_codigo` | BIGINT | PK | no |  |  |
| `id_usuario` | INTEGER | FK | no |  |  |
| `hash_codigo` | VARCHAR(255) |  | no |  |  |
| `creado_en` | TIMESTAMP |  | no | now() |  |
| `vence_en` | TIMESTAMP |  | no |  |  |
| `intentos` | SMALLINT |  | no | 0 |  |
| `usado` | BOOLEAN |  | no | false |  |

**Reglas que impone la base:**

- Verificación: `CHECK (vence_en > creado_en)`
- Verificación: `CHECK (hash_codigo ~~ '$argon2id$%')`
- Verificación: `CHECK (intentos >= 0)`
- Relación «solicita»: `FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario) ON DELETE CASCADE` (al borrar el padre: CASCADE)

##### 10.2 `intento_acceso`

Bitácora de cada intento de entrar, bueno o malo  
*Renglones en la base de demostración: 50*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_intento` | BIGINT | PK | no |  |  |
| `correo_intentado` | VARCHAR(120) |  | no |  |  |
| `exito` | BOOLEAN |  | no |  |  |
| `motivo` | VARCHAR(40) |  | no |  |  |
| `fecha` | TIMESTAMP |  | no | now() |  |
| `id_usuario` | INTEGER | FK | sí |  | NULL si el correo no existe |

**Reglas que impone la base:**

- Relación «registra»: `FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario) ON DELETE SET NULL` (al borrar el padre: SET NULL)

##### 10.3 `permiso`

Acción que se puede hacer en el sistema  
*Renglones en la base de demostración: 13*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `clave` | VARCHAR(30) | PK | no |  |  |
| `modulo` | VARCHAR(20) |  | no |  |  |
| `descripcion` | VARCHAR(200) |  | no |  |  |

##### 10.4 `rol`

Rol de trabajo; agrupa permisos  
*Renglones en la base de demostración: 7*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_rol` | SMALLINT | PK | no |  |  |
| `nombre` | VARCHAR(20) |  | no |  |  |
| `descripcion` | VARCHAR(200) |  | no |  |  |

**Reglas que impone la base:**

- Único: `UNIQUE (nombre)`

##### 10.5 `rol_permiso`

N:M rol-permiso  
*Renglones en la base de demostración: 18*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_rol` | SMALLINT | PK FK | no |  |  |
| `clave_permiso` | VARCHAR(30) | PK FK | no |  |  |

**Reglas que impone la base:**

- Relación «se concede en»: `FOREIGN KEY (clave_permiso) REFERENCES permiso(clave) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Relación «concede»: `FOREIGN KEY (id_rol) REFERENCES rol(id_rol) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)

##### 10.6 `usuario`

Persona que entra al sistema; solo se guarda el hash de su contraseña  
*Renglones en la base de demostración: 11*

| Columna | Tipo | Llave | Nulo | Por omisión | Descripción |
|---|---|---|---|---|---|
| `id_usuario` | INTEGER | PK | no |  |  |
| `correo` | VARCHAR(120) |  | no |  |  |
| `nombre` | VARCHAR(120) |  | no |  |  |
| `hash_contrasena` | VARCHAR(255) |  | no |  |  |
| `id_rol` | SMALLINT | FK | no |  |  |
| `id_empresa` | INTEGER |  | sí |  | empresa de la base nomina (NULL = proveedor). Sin FK: otra base. |
| `id_empleado` | INTEGER |  | sí |  | si el usuario es también trabajador (rol EMPLEADO). Sin FK: otra base. |
| `activo` | BOOLEAN |  | no | true |  |
| `debe_cambiar_contrasena` | BOOLEAN |  | no | true |  |
| `intentos_fallidos` | SMALLINT |  | no | 0 |  |
| `bloqueado_hasta` | TIMESTAMP |  | sí |  |  |
| `creado_en` | TIMESTAMP |  | no | now() |  |
| `ultimo_acceso` | TIMESTAMP |  | sí |  |  |

**Reglas que impone la base:**

- Verificación: `CHECK (correo ~~ '%_@_%.__%')`
- Verificación: `CHECK (hash_contrasena ~~ '$argon2id$%')`
- Verificación: `CHECK (intentos_fallidos >= 0)`
- Relación «desempeña»: `FOREIGN KEY (id_rol) REFERENCES rol(id_rol) ON DELETE RESTRICT` (al borrar el padre: RESTRICT)
- Único: `UNIQUE (correo)`

