---
title: "Entrevista de requerimientos · Sistema de nómina"
subtitle: "Para contestar rápido: marca una opción o escribe «OK» si aceptas la propuesta"
author: "Preparó: Claude (analista) · Contesta: Leonardo Aguayo Lemus (ejecutivo de la empresa)"
date: "21 de octubre de 2026 · versión 1.0"
---

# Cómo contestar

- Cada pregunta trae **opciones** y una **propuesta** (la que usaré si no dices otra cosa).
- Para ir rápido basta con escribir el número y **OK**, o el número y tu respuesta:
  `3 OK · 7 quincenal · 12 no, también PTU`.
- Las palabras de contabilidad vienen explicadas en *cursiva* la primera vez que salen.
- Tú actúas como **director(a) general de la empresa cliente**; yo como el analista del
  proveedor del software. Lo que no sepas, déjalo en blanco: se queda la propuesta.

# A. Identidad: quién vende y quién compra

Como no hay empresa real, propongo **dos marcas inventadas** (ninguna existe; los RFC serán
ficticios pero con formato válido):

| # | Pregunta | Propuesta |
|---|---|---|
| 1 | **El producto (lo que vendemos).** ¿Te gusta el nombre? | **Raya** · *sistema de nómina*. Viene de la "lista de raya", el papel donde las haciendas y talleres anotaban lo que se le pagaba a cada trabajador: la nómina antes de las computadoras. Lema: *"Lo justo, a tiempo."* |
| 2 | **La empresa cliente (donde eres ejecutivo).** ¿Giro y nombre? | **Molinos y Hornos Teocintle, S.A. de C.V.**, nombre comercial **Teocintle Panadería**. Panificadora fundada en 2015 en Puebla, con planta de producción y 3 sucursales. Se eligió el giro porque obliga a resolver casi todos los casos de nómina: turnos de noche (panaderos), domingos y días festivos trabajados, choferes de reparto (riesgo de trabajo), vendedores con comisión y personal administrativo. |
| 3 | ¿Cuántos empleados simulamos? | ☐ 15 ☐ **40** ☐ 120 |
| 4 | ¿En qué estado está la empresa? (cambia el *impuesto sobre nómina* estatal y la zona de salario mínimo) | ☐ **Puebla** (ISN 3 %) ☐ CDMX (ISN 4 %) ☐ Edo. Méx. ☐ Frontera norte (salario mínimo más alto) |

> *Impuesto sobre nómina (ISN):* lo cobra cada estado al patrón (no al trabajador) por pagar sueldos. Es un porcentaje del total de la nómina.

# B. Contratación y empleados

| # | Pregunta | Opciones | Propuesta |
|---|---|---|---|
| 5 | ¿Qué tipos de contrato usa la empresa? La ley (art. 35 LFT) reconoce **4 duraciones**: obra determinada, tiempo determinado, por temporada y tiempo indeterminado, y **2 modalidades** que se les pueden sumar: a prueba (máx. 30 días, o 180 para gerentes) y capacitación inicial (máx. 3 meses, o 6). El SAT además pide catalogar el contrato con su propia lista de 10 claves. | Marca los que apliquen | **Todos**: indeterminado para planta, temporada para los picos de venta (pan de muerto en octubre-noviembre y roscas en enero), prueba y capacitación para nuevos ingresos |
| 6 | ¿Hay sindicato? | ☐ Sí ☐ **No** | No (más simple; se deja preparado el descuento de cuota sindical) |
| 7 | ¿Cada cuánto se paga? | ☐ Semanal ☐ Catorcenal ☐ **Quincenal** ☐ Mensual ☐ Mixto | **Mixto**: producción y reparto **semanal**; administración **quincenal** |
| 8 | Turnos | ☐ Diurno ☐ Nocturno ☐ Mixto | Los tres (los panaderos entran de noche) |
| 9 | ¿Cómo se registra la asistencia? Desde 2027 la ley **obliga** a registrar electrónicamente la hora de entrada y salida (art. 132-XXXIV, reforma de mayo 2026). | ☐ Reloj checador ☐ App ☐ Supervisor anota ☐ Excel | **Reloj checador** que exporta un archivo, y el **supervisor** confirma incidencias |
| 10 | ¿Quién da de alta a un empleado nuevo y con qué datos mínimos? | | **RH** captura; el sistema exige RFC, CURP, NSS (*número de seguridad social del IMSS*), nombre, fecha de ingreso, puesto, salario, tipo de contrato y jornada |
| 11 | ¿Se guardan documentos del expediente? (INE, comprobante de domicilio, contrato firmado, acta de nacimiento) | ☐ **Sí** ☐ No | Sí, como archivos **fuera de la base** (la base guarda solo dónde están y una huella para detectar alteraciones) |

# C. Prestaciones (lo que el trabajador recibe además del sueldo)

Las **de ley** son obligatorias y el sistema las calcula siempre. Las **superiores** son
las que una "empresa buena" agrega; el sistema debe permitir activarlas por puesto o por
empleado.

| # | Prestación | De ley (mínimo) | ¿Teocintle da más? (propuesta) |
|---|---|---|---|
| 12 | Aguinaldo | 15 días de salario, antes del 20 de dic. | **20 días** |
| 13 | Vacaciones | 12 días el 1.er año, +2 por año hasta 20, luego +2 cada 5 años | Las de ley |
| 14 | *Prima vacacional* (pago extra para que el descanso no salga del bolsillo del trabajador) | 25 % del salario de los días de vacaciones | **30 %** |
| 15 | Prima dominical | 25 % extra si se trabaja en domingo | Las de ley |
| 16 | Días festivos trabajados | Salario doble además del día | Las de ley |
| 17 | Horas extra | Dobles hasta 9 h por semana (2026); las que pasen de eso, triples | Las de ley |
| 18 | *PTU* (reparto de utilidades: 10 % de la ganancia de la empresa se reparte entre los trabajadores en mayo) | Obligatoria | ☐ **Incluir el cálculo** ☐ Fuera del alcance |
| 19 | Vales de despensa | No es de ley | **Sí, 1,200 pesos al mes** (el sistema calcula qué parte queda libre de impuestos e IMSS) |
| 20 | *Fondo de ahorro* (el trabajador y la empresa ahorran la misma cantidad y se entrega cada año) | No es de ley | **Sí, 5 % + 5 %** |
| 21 | Premio de puntualidad y de asistencia | No es de ley | **Sí, 10 % cada uno** si no hay retardos/faltas en el periodo |
| 22 | Seguro de gastos médicos mayores | No es de ley | Solo gerentes |
| 23 | Comisiones de venta | — | Vendedores de sucursal: **2 %** de lo vendido |

# D. Incidencias (lo que cambia el pago de un periodo)

| # | Pregunta | Propuesta |
|---|---|---|
| 24 | ¿Qué incidencias reportan los supervisores? | Faltas, retardos, horas extra, incapacidad (*el IMSS paga esos días, no el patrón*), permisos con y sin goce, vacaciones, domingo trabajado, festivo trabajado, **y daños/averías** (se rompió algo) |
| 25 | ¿Un retardo descuenta? | 3 retardos en el periodo = 1 falta, y se pierde el premio de puntualidad |
| 26 | ¿Quién aprueba una incidencia antes de que afecte el pago? | El **supervisor** la captura, **RH** la aprueba; nóminas no puede modificarla |
| 27 | Daños: ¿se le cobra al trabajador? | Solo si firma de acuerdo, en abonos de máximo 30 % del excedente del salario mínimo (art. 110 LFT); si no, solo se registra |

# E. Descuentos

| # | Pregunta | Propuesta |
|---|---|---|
| 28 | ¿Qué descuentos maneja? | ISR, IMSS (parte del trabajador), crédito **INFONAVIT** (vivienda), crédito **FONACOT** (préstamo para el consumo), **préstamo personal de la empresa**, **pensión alimenticia** (por orden de juez), caja/fondo de ahorro |
| 29 | Préstamos de la empresa: ¿con interés? | Sin interés, máximo un mes de sueldo (art. 110 LFT) |
| 30 | Si los descuentos superan lo que gana en el periodo | El sistema **no permite neto negativo**: avisa y difiere el préstamo, nunca la pensión alimenticia |

# F. Forma de pago

| # | Pregunta | Propuesta |
|---|---|---|
| 31 | ¿Cómo se paga? | Transferencia bancaria al banco **que elija el trabajador** (la ley exige su consentimiento: art. 101 LFT), o efectivo/cheque si así lo pide |
| 32 | ¿Cómo elige el trabajador? | Le llega un **correo** con un formulario: banco, CLABE y aceptación. RH solo lo valida (la CLABE trae un dígito verificador que se comprueba solo) |
| 33 | ¿El sistema genera el archivo para el banco (*dispersión*)? | **Sí**, un archivo por banco con el formato del banco (simulado) |

# G. Recibo de nómina y timbrado

El recibo con validez fiscal es un **CFDI de nómina**: un archivo XML con un formato que fija
el SAT, firmado con el **Certificado de Sello Digital (CSD)** de la empresa (archivos `.cer` y
`.key`). Luego lo "timbra" un **PAC** (*Proveedor Autorizado de Certificación*), que lo
revisa, le pone un folio único (UUID) y su propio sello. Eso cuesta por recibo.

| # | Pregunta | Propuesta |
|---|---|---|
| 34 | Timbrado | Se construye un **PAC simulado** que hace lo mismo que uno real (valida contra el esquema oficial del SAT, pone UUID, fecha y sello) pero con una **llave de pruebas propia**. Todo XML lleva una leyenda de "SIN VALIDEZ FISCAL". |
| 35 | CSD de la empresa | Se generan `.cer`/`.key` **de prueba** con el mismo formato que los del SAT (RSA 2048, llave cifrada con contraseña) |
| 36 | ¿Qué recibe el trabajador? | Correo con su **PDF** (diseño de la marca) y su **XML**; el correo ya va redactado |
| 37 | ¿Envío real de correos? | **No**: se mandan a un buzón de pruebas local que se puede abrir y revisar (nadie real recibe nada) |
| 38 | ¿Cancelación de recibos? | Sí, simulada, con motivo (catálogo del SAT) |

# H. Finanzas y fuentes de datos

| # | Pregunta | Propuesta |
|---|---|---|
| 39 | ¿De dónde salen los datos hoy? | De un **Excel** de RH (empleados) y del reloj checador; el sistema **importa** ese Excel con una plantilla |
| 40 | ¿Qué necesita Finanzas del sistema? | Costo total por periodo (sueldos + cuotas patronales IMSS + INFONAVIT + ISN), por centro de costos (planta, cada sucursal, administración) y exportación a Excel |
| 41 | ¿Pólizas contables? | Fuera del alcance (se deja el reporte que las alimentaría) |
| 42 | Cálculo anual de ISR, finiquitos y liquidaciones | ☐ **Finiquito y liquidación sí** ☐ Anual sí ☐ Ninguno |

# I. Usuarios y permisos

| # | Rol | Puede | ¿Correcto? |
|---|---|---|---|
| 43 | **Proveedor (soporte de Raya)** | Registrar la empresa cliente al vender el sistema (la app empieza vacía) | |
| 44 | **Director(a) general** (tú) | Ver todo, autorizar el pago de cada nómina | |
| 45 | **Recursos Humanos** | Empleados, contratos, prestaciones, aprobar incidencias | |
| 46 | **Nóminas** | Calcular, revisar, timbrar y enviar recibos; no puede cambiar salarios | |
| 47 | **Supervisor** | Capturar incidencias **solo de su área** | |
| 48 | **Finanzas / Contador** | Reportes de costo, solo lectura | |
| 49 | **Empleado** | Ver y descargar *sus* recibos, elegir forma de pago | |
| 50 | Contraseñas | Guardadas como **hash Argon2** (nadie, ni el administrador, puede verlas); bloqueo tras 5 intentos | |

# J. Interfaz y entregables

| # | Pregunta | Opciones | Propuesta |
|---|---|---|---|
| 51 | ¿De qué ERP nos inspiramos para el diseño? (*ERP: sistema que maneja todos los procesos de una empresa*) | ☐ **SAP Fiori** ☐ Odoo ☐ Oracle HCM ☐ Workday | **SAP Fiori**: menú lateral, tarjetas, tablas limpias, estados con color |
| 52 | Aplicación | ☐ **Escritorio (Python + CustomTkinter)** ☐ Web | Escritorio, igual que tus proyectos anteriores |
| 53 | ¿CRUD obligatorio? (*alta, consulta, cambio y baja*) | | **Empleados** completo, con su interfaz |
| 54 | Metodología | ☐ Cascada ☐ Scrum ☐ **Híbrida** | **Híbrida**: requerimientos cerrados con esta entrevista (cascada) y construcción en *sprints* de una semana (Scrum), porque las reglas de nómina cambian cada año |
| 55 | Repositorio | | **GitHub privado**, se sube al final; ramas por fase y *pull requests* listos |

# K. Preguntas abiertas

56. ¿Algo del proceso de nómina de tu empresa (real o imaginada) que no esté aquí?
57. ¿Hay una fecha de entrega o un avance que el profesor vaya a revisar primero?
58. ¿El profesor pidió algún formato de documento (portada, índice, normas APA, número de diagramas)?
59. ¿Ya encontraste la foto del modelo E-R del laboratorio escolar? Mándala y lo ajusto.
