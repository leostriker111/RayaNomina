---
title: "Especificación de Requerimientos de Software (SRS)"
subtitle: "Raya · Sistema de nómina · versión 1.0 para Molinos y Hornos Teocintle, S.A. de C.V."
author: "Raya Software · Análisis: Claude Opus 5.5 (Anthropic) · Cliente: Leonardo Aguayo Lemus (Dirección General)"
date: "21 de octubre de 2026 · Documento RS-NOM-01 · versión 2.0 (cerrada con la entrevista RS-NOM-00)"
toc: true
---

# 1. Introducción

## 1.1 Propósito

Este documento define **qué debe hacer** Raya, el sistema de nómina que se entregará a
Molinos y Hornos Teocintle, S.A. de C.V. ("el Cliente"). Es el contrato técnico entre el
Cliente y Raya Software: lo que aquí no está, no se construye; lo que aquí está, se prueba.
Sigue la estructura de ISO/IEC/IEEE 29148:2018.

## 1.2 Alcance

Raya calcula, autoriza, paga, timbra y entrega la nómina de trabajadores asalariados
(régimen 02 del SAT) en México, conforme a la LFT, LSS, LINFONAVIT y LISR vigentes en 2026,
y mantiene el expediente laboral y la bitácora de quién hizo qué.

**Fuera del alcance de la versión 1.0:** declaración anual de ISR del trabajador, pólizas
contables, conexión real con IDSE/SUA del IMSS, conexión real con un PAC y dispersión real
a bancos. Para cada uno se entrega un **simulador** con la misma interfaz, de modo que
sustituirlo por el servicio real solo cambie un módulo.

## 1.3 Definiciones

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

## 1.4 Referencias

Las fuentes oficiales están en `escolar/fuentes_oficiales/`; la lista con formato APA está
en el documento escolar de fundamentos.

## 1.5 Nomenclatura de este documento

| Prefijo | Significa | Ejemplo |
|---|---|---|
| RF-MOD-NN | Requerimiento funcional del módulo MOD | RF-CAL-03 |
| RN-NN | Regla de negocio (de dónde sale un número o una restricción) | RN-12 |
| RNF-NN | Requerimiento no funcional (calidad, seguridad, rendimiento) | RNF-04 |
| CU-NN | Caso de uso (documento 02) | CU-07 |

**Prioridad (MoSCoW):** **D** = Debe (sin esto no se entrega), **Db** = Debería, **P** = Podría.
**Verificación:** **Pr** = prueba automatizada, **In** = inspección, **De** = demostración.

# 2. Descripción general

## 2.1 Perspectiva del producto

Aplicación de escritorio para Windows que trabaja contra dos bases PostgreSQL: `nomina`
(datos de la empresa) y `nomina_acceso` (usuarios y contraseñas). Los archivos (XML, PDF,
expedientes) se guardan en un **almacén de archivos** en disco; la base guarda la ruta y su
huella SHA-256.

## 2.2 Usuarios

| Rol | Descripción | Frecuencia de uso |
|---|---|---|
| Proveedor (soporte Raya) | Registra la empresa cliente al instalar | Una vez |
| Director(a) general | Autoriza cada nómina; ve todo | Cada periodo |
| Recursos Humanos | Empleados, contratos, prestaciones; aprueba incidencias | Diario |
| Nóminas | Calcula, revisa, timbra y entrega | Cada periodo |
| Supervisor | Captura incidencias de su área | Diario |
| Finanzas / Contador | Consulta costos y reportes | Cada periodo |
| Empleado | Consulta sus recibos y elige forma de pago | Ocasional |

## 2.3 Restricciones

- **R-01** El cálculo debe apegarse a la ley vigente; los valores que cambian (UMA, salario
  mínimo, tarifas, porcentajes) **no** pueden estar escritos en el código: viven en tablas
  de parámetros por año.
- **R-02** El CFDI debe validar contra los XSD oficiales del SAT (cfdv40, nomina12, TFD11).
- **R-03** Las contraseñas no se guardan; solo su hash Argon2id.
- **R-04** Lenguaje Python 3.12, PostgreSQL 18, interfaz CustomTkinter.

## 2.4 Supuestos

- La empresa tributa en el régimen general de ley de personas morales (601).
- Un solo registro patronal; clase de riesgo II (panificación) con prima inicial.
- La empresa tiene sindicato; parte del personal operativo está sindicalizado.
- La entrevista RS-NOM-00 quedó cerrada el 21 de octubre de 2026; sus resoluciones están
  incorporadas en esta versión (cambios marcados con **[v2]**).

# 3. Requerimientos funcionales

## 3.1 Empresa y configuración (EMP)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-EMP-01 | El sistema debe arrancar **vacío** y permitir solo al rol Proveedor registrar la empresa cliente: razón social, RFC, régimen fiscal, registro patronal, clase de riesgo y prima, estado, código postal del domicilio fiscal y zona salarial. | D | De |
| RF-EMP-02 | Debe validar el RFC de la empresa (12 caracteres, fecha válida y dígito verificador). | D | Pr |
| RF-EMP-03 | Debe recibir el CSD (.cer, .key y contraseña), comprobar que la llave abre con la contraseña, que corresponde al certificado, que el certificado está vigente y que es del RFC de la empresa. | D | Pr |
| RF-EMP-04 | Debe administrar áreas/centros de costo, puestos (con su clase de riesgo y salario de referencia) y turnos (diurno, nocturno, mixto, con horario). | D | De |
| RF-EMP-05 | Debe tener una tabla de **parámetros por año** (UMA, salarios mínimos, tarifa ISR, subsidio, cuotas IMSS, límites de jornada) que el Proveedor actualiza sin tocar código. | D | In |

## 3.2 Usuarios y seguridad (USR)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-USR-01 | Inicio de sesión con correo y contraseña. | D | Pr |
| RF-USR-02 | Bloquear 15 minutos tras 5 intentos fallidos consecutivos; registrar cada intento. | D | Pr |
| RF-USR-03 | Cada usuario tiene un rol; cada rol, una lista de permisos (RN-40). Un supervisor queda ligado a una o más áreas y solo ve esas. | D | Pr |
| RF-USR-04 | Contraseña mínima de 10 caracteres con letras y números; cambio obligatorio en el primer acceso. | Db | Pr |
| RF-USR-05 | Toda alta, cambio o baja de datos sensibles (salario, cuenta bancaria, contrato) queda en una **bitácora de auditoría** con usuario, fecha, valor anterior y nuevo. | D | Pr |
| RF-USR-06 | **[v2]** Recuperación de contraseña: el usuario pide un código de 6 dígitos que llega a su correo, vence en 15 minutos, se invalida tras 3 intentos o al usarse y se guarda solo como hash. La respuesta es la misma exista o no el correo. | D | Pr |
| RF-USR-07 | **[v2]** El Proveedor y Dirección crean usuarios; el sistema genera una contraseña temporal que se muestra una sola vez y obliga a cambiarla. Ningún usuario se borra: se desactiva. | D | Pr |

## 3.3 Empleados y contratos (EMPL) — CRUD obligatorio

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

## 3.4 Forma de pago (PAG)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-PAG-01 | **[v2]** La forma de pago (transferencia con banco y CLABE, efectivo o cheque) se captura en el **alta** del empleado, tal como la eligió en el formato que firma al contratarse; para cambiarla, el trabajador entrega un formato nuevo y Recursos Humanos lo registra. No se envía correo. | D | Pr |
| RF-PAG-02 | Validar la CLABE (18 dígitos, dígito de control) y que los 3 primeros dígitos correspondan al banco elegido (catálogo c_Banco). | D | Pr |
| RF-PAG-03 | Guardar la **evidencia del consentimiento** (fecha, medio, texto aceptado) conforme al art. 101 LFT. | D | In |

## 3.5 Prestaciones (PRE)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-PRE-01 | Las prestaciones de ley (aguinaldo, vacaciones, prima vacacional, prima dominical, descanso obligatorio) vienen activadas y **no pueden quedar por debajo del mínimo legal**. | D | Pr |
| RF-PRE-02 | Permitir prestaciones **superiores** por política (todos), por puesto o por empleado: más días de aguinaldo, mayor % de prima vacacional, vales de despensa, fondo de ahorro, premios de puntualidad y asistencia, seguro de gastos médicos, comisiones. | D | Pr |
| RF-PRE-03 | Cada prestación tiene su clave SAT de percepción y su tratamiento: cuánto exenta de ISR y cuánto integra al SBC (RN-20 a RN-27). | D | Pr |
| RF-PRE-04 | **[v2]** Sindicato: el contrato indica si el trabajador es sindicalizado; a ellos, y solo a ellos, se les descuenta la cuota sindical ordinaria (% del sueldo fijado en la política, RN-17). | D | Pr |

## 3.6 Asistencia e incidencias (INC)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-INC-01 | **[v2]** Importar el registro de asistencia en **Excel (.xlsx) o CSV**, en dos formatos: lecturas de un **escáner QR** (`fecha_hora, codigo`) o jornadas de reloj checador (`numero_empleado, fecha, entrada, salida`); armar entradas y salidas (incluidos turnos que cruzan la medianoche) y guardarlas como **registro electrónico de jornada** (art. 132-XXXIV LFT), conservando el archivo original como evidencia. | D | Pr |
| RF-INC-02 | Derivar automáticamente faltas, retardos y horas extra del registro, para que el supervisor las confirme. | Db | Pr |
| RF-INC-03 | El supervisor captura incidencias de su área: falta, retardo, horas extra, incapacidad (con folio del IMSS y tipo), permiso con y sin goce, vacaciones, domingo trabajado, festivo trabajado, **daño o avería** (con descripción y monto). | D | Pr |
| RF-INC-04 | RH aprueba o rechaza cada incidencia con comentario; solo las aprobadas afectan el cálculo. | D | Pr |
| RF-INC-05 | Rechazar horas extra que excedan los límites semanales del año (RN-14) y avisar. | D | Pr |
| RF-INC-06 | **[v2]** Imprimir gafetes con código QR (`RAYA-<número de empleado>`) y exportar el registro de jornada a Excel para entregarlo a la autoridad laboral. | D | De |

## 3.7 Cálculo (CAL)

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

## 3.8 Autorización y pago (AUT)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-AUT-01 | Nóminas envía la prenómina a autorización con un resumen: número de empleados, total de percepciones, deducciones, neto y costo patronal. | D | De |
| RF-AUT-02 | El Director autoriza o rechaza con motivo; una nómina autorizada ya no se puede recalcular. | D | Pr |
| RF-AUT-03 | Generar el **archivo de dispersión** por banco (layout de texto con cuenta, nombre, importe y referencia) y un listado para pagos en efectivo. | D | Pr |

## 3.9 CFDI y timbrado (CFD)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-CFD-01 | Generar por empleado el CFDI 4.0 tipo "N" con complemento de nómina 1.2: emisor, receptor, percepciones, deducciones, otros pagos (subsidio), incapacidades y horas extra. | D | Pr |
| RF-CFD-02 | Calcular la **cadena original** con las XSLT oficiales del SAT y **sellarla** con la llave del CSD (RSA-SHA256), incluyendo número de certificado y certificado en Base64. | D | Pr |
| RF-CFD-03 | Validar el XML contra los XSD oficiales antes de enviarlo. | D | Pr |
| RF-CFD-04 | Enviar al **PAC simulado**, que valida estructura y sello, asigna UUID y fecha de timbrado, sella con su propia llave y devuelve el Timbre Fiscal Digital 1.1. | D | Pr |
| RF-CFD-05 | Si el PAC rechaza, guardar el código y mensaje de error y permitir corregir y reintentar sin duplicar folios. | D | Pr |
| RF-CFD-06 | Cancelar un CFDI timbrado con motivo del catálogo del SAT (01 a 04) y, si aplica, el UUID que lo sustituye. | Db | Pr |

## 3.10 Recibo, correo y archivo (REC)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-REC-01 | Generar el recibo en **PDF** con la identidad de la empresa: datos del patrón y trabajador, periodo, percepciones, deducciones, neto en número y letra, UUID, sellos y código QR de verificación. | D | De |
| RF-REC-02 | Enviar a cada trabajador un **correo con formato** (asunto, saludo, resumen del periodo y neto) y los adjuntos PDF y XML. | D | De |
| RF-REC-03 | Guardar XML y PDF en el almacén de archivos (RNF-08) y en la base solo su ruta, tamaño y SHA-256. | D | Pr |
| RF-REC-04 | El empleado puede consultar y descargar sus recibos de los últimos 5 años. | Db | De |
| RF-REC-05 | **[v2]** Los correos se envían en modo **PRUEBA** (buzón local) o **REAL** (servidor SMTP configurado en `raya.ini`, con opción de redirigir todo a una bandeja de revisión). Cada correo indica en su pie si es real o simulado y cada registro guarda su modo y a quién llegó. | D | Pr |

## 3.11 Reportes (REP)

| ID | Requerimiento | Prioridad | Verif. |
|---|---|---|---|
| RF-REP-01 | Costo total del periodo por centro de costo: percepciones, cuotas patronales IMSS por ramo, INFONAVIT 5 %, ISN 3 %. | D | Pr |
| RF-REP-02 | Acumulados por empleado en el año (base para el cálculo anual y constancias). | Db | Pr |
| RF-REP-03 | ISR retenido del mes por enterar al SAT y cuotas IMSS por pagar. | Db | Pr |
| RF-REP-04 | Exportar cualquier reporte a Excel. | Db | De |

# 4. Reglas de negocio (con su fundamento)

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

# 5. Requerimientos no funcionales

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

# 6. Requerimientos de interfaces externas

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

# 7. Matriz de trazabilidad (resumen)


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

