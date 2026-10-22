---
title: "Fundamentos de nómina en México"
subtitle: "Conceptos explicados desde cero · material de apoyo del proyecto Raya"
author: "Claude Opus 5.5 (Anthropic) · para Leonardo Aguayo Lemus · 4NV40 Administración de Bases de Datos, UPIICSA-IPN"
date: "22 de octubre de 2026 · Documento escolar E-01"
toc: true
---

# 1. Para qué sirve este documento

Un sistema de nómina no se puede diseñar sin entender **qué es lo que calcula**. Este
documento explica, con ejemplos y analogías, cada concepto que aparece en Raya. Las cifras
son las vigentes en 2026 y cada regla trae entre paréntesis el artículo de la ley de donde
sale; al final están las referencias en formato APA (7.ª edición).

> **Separación de documentos.** Lo que aquí se explica sustenta los documentos
> profesionales (requerimientos, modelo de datos), pero este es material de estudio: los
> documentos profesionales citan la regla; este explica el porqué.

# 2. La idea general: del sueldo bruto al neto

**Analogía.** Piense en el recibo como el ticket del súper al revés: primero se suman todos
los conceptos que la empresa le paga al trabajador (*percepciones*); luego se restan los que
se le retienen (*deducciones*); lo que queda es lo que de verdad llega a su cuenta (*neto*).

| Término | Qué es | Ejemplo semanal de un panadero (450 diarios) |
|---|---|---|
| Salario diario | Lo pactado por cada día | 450.00 |
| Percepciones | Todo lo que se le paga: sueldo, horas extra, primas, premios, vales | 5,526.32 |
| Deducciones | Lo que se le retiene: ISR, cuota del IMSS, fondo de ahorro, cuota sindical | 1,222.11 |
| **Neto** | Percepciones − deducciones; lo que cobra | **4,304.21** |
| Costo patronal | Lo que la empresa paga **además** (IMSS patronal, INFONAVIT, impuesto estatal) | 1,355.77 |

Los números son de un recibo real de la demostración (empleado T0008, semana 42 de 2026).

## 2.1 Salario diario, semanal, quincenal y mensual

La ley fija todo **por día** (art. 82 y 88 LFT). Para pasar a otros periodos:

- Semana: salario diario × 7.
- Quincena: salario diario × 15.
- Mes: salario diario × 30.4. ¿Por qué 30.4? Porque 365 días ÷ 12 meses = 30.4: el SAT usa ese
  número para que las tablas mensuales sirvan a cualquier periodo.

## 2.2 La UMA: la "regla" con que se mide casi todo

La **Unidad de Medida y Actualización** (UMA) es un valor en pesos que publica el INEGI cada
año (117.31 diarios desde el 1 de febrero de 2026). Desde 2016 ya no se usa el salario mínimo
para medir multas, topes y exenciones, sino la UMA.

**Analogía.** El salario mínimo es lo menos que se le puede pagar a una persona; la UMA es la
"regla" para medir todo lo demás. Así, si sube el mínimo no se disparan automáticamente
todas las multas y topes del país.

# 3. Percepciones

## 3.1 Sueldo, horas extra y prima dominical

| Concepto | Regla | Ley |
|---|---|---|
| Sueldo | Salario diario × días pagados del periodo | Arts. 82, 88 LFT |
| Horas extra dobles | Las primeras horas extra de la semana se pagan al doble. En 2026 el límite es 9 horas por semana | Arts. 66, 67 LFT; reforma DOF 01-05-2026 |
| Horas extra triples | Las que pasan del límite, hasta 4 más, se pagan al triple | Art. 68 LFT |
| Prima dominical | Quien trabaja en domingo recibe un 25 % extra de su salario diario | Art. 71 LFT |
| Día festivo trabajado | Salario doble además del salario del día | Art. 75 LFT |

**La reforma de las 40 horas** (DOF 1 de mayo de 2026) baja la jornada semanal de 48 horas en
2026 a 40 horas en 2030, en pasos de dos horas por año, y sube el límite de horas extra dobles
de 9 a 12. Por eso en Raya estos límites viven en una **tabla por año** y no en el código: el
año que cambien, se actualiza la tabla.

## 3.2 Prestaciones de ley

Son los pagos que la ley obliga a dar, aunque el contrato no los mencione.

| Prestación | Mínimo de ley | Teocintle da | Ley |
|---|---|---|---|
| Aguinaldo | 15 días de salario antes del 20 de diciembre | 20 días | Art. 87 LFT |
| Vacaciones | 12 días el primer año, +2 por año hasta 20; luego +2 cada 5 años | Las de ley | Art. 76 LFT |
| Prima vacacional | 25 % del salario de los días de vacaciones | 30 % | Art. 80 LFT |
| Participación de utilidades (PTU) | 10 % de la ganancia de la empresa, repartido en mayo | Conforme a la ley | Arts. 117–131 LFT |

**Analogía de la prima vacacional.** Irse de vacaciones cuesta más que quedarse en casa; la
prima es el "extra" para que el descanso no salga del bolsillo del trabajador.

## 3.3 Prestaciones superiores (las que pone la empresa)

Vales de despensa, fondo de ahorro, premios de puntualidad y asistencia, seguro de gastos
médicos, comisiones. No son obligatorias; si la empresa las da, deben tratarse con las reglas
fiscales de cada una.

**Fondo de ahorro.** El trabajador aparta un porcentaje de su sueldo y la empresa pone la misma
cantidad; se entrega todo al año. En Teocintle, 5 % + 5 %.

## 3.4 Gravado y exento: por qué un pago se divide en dos

Cada percepción se separa en una parte **exenta** (que no paga ISR) y una **gravada** (que sí).
La ley fija hasta cuánto es exento (art. 93 LISR):

| Percepción | Exento hasta |
|---|---|
| Horas extra | Todo, si gana el mínimo; si no, la mitad, sin pasar de 5 UMA por semana |
| Prima dominical | 1 UMA por domingo |
| Aguinaldo | 30 UMA al año |
| Prima vacacional y PTU | 15 UMA al año cada una |
| Vales y fondo de ahorro (previsión social) | Exentos, salvo que sueldo + previsión pasen de 7 UMA anuales |

# 4. Deducciones

## 4.1 ISR y subsidio para el empleo

El **Impuesto Sobre la Renta** se calcula con una **tarifa** (art. 96 LISR, Anexo 8 de la
Resolución Miscelánea Fiscal 2026). La tarifa tiene renglones: se busca en cuál cae el
ingreso gravado, se toma su cuota fija y se le suma un porcentaje sobre lo que excede el
límite inferior.

**Ejemplo (10,000 pesos al mes).** Cae en el tercer renglón: cuota fija 420.95 más 10.88 % de
(10,000 − 7,168.52) = 420.95 + 308.07 = **729.02**.

**Subsidio para el empleo.** Para quien gana poco (hasta 11,492.66 al mes en 2026), el Estado
"regala" 15.02 % de la UMA mensual (535.65) que se resta del ISR. Nunca se entrega en
efectivo lo que sobre.

## 4.2 IMSS

El **Instituto Mexicano del Seguro Social** se paga entre el trabajador y la empresa, por
ramos de seguro (enfermedad, invalidez, retiro, cesantía, guarderías...). La base es el
**Salario Base de Cotización** (SBC).

- **Salario Diario Integrado (SDI)**: el salario diario "inflado" con la parte diaria del
  aguinaldo y la prima vacacional. Factor = 1 + (días de aguinaldo + días de vacaciones × % de
  prima) / 365. Para un trabajador de Teocintle con 3 años: 1 + (20 + 16 × 30 %) / 365 = 1.0679.
- **SBC**: el SDI con piso de un salario mínimo y tope de 25 UMA (arts. 27 y 28 LSS).

**Analogía.** El IMSS es una alcancía común: todos los trabajadores y patrones aportan cada
semana, y de ahí se paga el doctor, la incapacidad o la pensión de quien lo necesite.

## 4.3 INFONAVIT y FONACOT

- **INFONAVIT** (vivienda): la empresa aporta 5 % del SBC al fondo de vivienda del
  trabajador; si el trabajador tiene un crédito hipotecario, además se le descuenta su abono
  (en porcentaje, cuota fija o "veces UMA").
- **FONACOT** (crédito para consumo): descuento fijo que no puede pasar del 20 % del salario.

## 4.4 Pensión alimenticia, préstamos y cuota sindical

| Descuento | Regla | Ley |
|---|---|---|
| Pensión alimenticia | La ordena un juez; va antes que cualquier crédito y nunca se difiere | Art. 110-V LFT |
| Préstamo de la empresa | Sin intereses; los abonos no pueden pasar del 30 % de lo que excede al salario mínimo | Art. 110-I LFT |
| Cuota sindical | Solo al trabajador sindicalizado, en el porcentaje de los estatutos | Art. 110-VI LFT |
| Daños | Solo con conformidad del trabajador y con el mismo límite del 30 % | Art. 110-I LFT |

**Orden de cobro (prelación).** Si el sueldo no alcanza para todo, se cobra en orden: ISR,
IMSS, pensión, INFONAVIT, FONACOT, cuota sindical, préstamos, daños, fondo de ahorro. Lo que no
alcanza se deja para el siguiente periodo. **El neto nunca puede ser negativo.**

## 4.5 ¿Y el ISSSTE?

El ISSSTE es el equivalente del IMSS para los **trabajadores del gobierno**. Teocintle es una
empresa privada: sus trabajadores cotizan al IMSS. Raya no calcula ISSSTE.

# 5. Contratos de trabajo

La Ley Federal del Trabajo reconoce **cuatro duraciones** (art. 35):

| Duración | Cuándo se usa | Ejemplo en Teocintle |
|---|---|---|
| Por tiempo indeterminado | La regla general: si no se dice otra cosa, es este | Panaderos de planta |
| Por tiempo determinado | Solo si la naturaleza del trabajo lo exige o para sustituir a alguien (art. 37) | Cubrir una incapacidad larga |
| Por obra determinada | Para una obra concreta que termina | Remodelar el horno |
| Por temporada | Trabajo que se repite en ciertas épocas | Pan de muerto y roscas de reyes |

Y **dos modalidades** que se pueden sumar a un contrato indeterminado (o de más de 180 días):

| Modalidad | Duración máxima | Ley |
|---|---|---|
| A prueba | 30 días (180 para puestos de dirección o técnicos) | Art. 39-A |
| Capacitación inicial | 3 meses (6 para dirección) | Art. 39-B |

El SAT además pide clasificar el contrato con su catálogo **c_TipoContrato** (10 claves, por
ejemplo 01 "por tiempo indeterminado", 04 "por temporada", 05 "sujeto a prueba").

**Respuesta a la duda inicial del proyecto.** Sí: la ley contempla cuatro tipos por su
duración; la prueba y la capacitación no son tipos aparte sino modalidades que se agregan.

# 6. El comprobante fiscal (CFDI de nómina)

Desde 2014 todo recibo de nómina debe ser un **CFDI**: un archivo XML con un formato fijo del
SAT (versión 4.0 con el complemento de nómina 1.2).

1. La empresa arma el XML con todos los importes.
2. Lo **sella** con su Certificado de Sello Digital (CSD): una firma electrónica que prueba
   quién lo emitió y que nadie lo cambió.
3. Lo envía a un **PAC** (Proveedor Autorizado de Certificación), que revisa que todo esté
   bien y le pone el **timbre**: un folio único (UUID) y el sello del SAT.

**Analogía.** El sello de la empresa es su firma en el recibo; el timbre del PAC es el
notario que certifica que la firma es auténtica y le pone número de folio.

En Raya el PAC es **simulado**: hace las mismas validaciones con una llave de pruebas, porque
un PAC real cobra por recibo y daría validez fiscal a datos ficticios.

# 7. Impuesto sobre nómina

Lo cobra cada estado al **patrón** por pagar sueldos; no se le descuenta al trabajador. En
Puebla es el 3 % de las remuneraciones.

# 8. Referencias

Cámara de Diputados del H. Congreso de la Unión. (2026a). *Ley Federal del Trabajo* (última
reforma publicada en el DOF el 14 de mayo de 2026). https://www.diputados.gob.mx/LeyesBiblio/pdf/LFT.pdf

Cámara de Diputados del H. Congreso de la Unión. (2026b). *Ley del Seguro Social* (última
reforma publicada en el DOF el 15 de enero de 2026). https://www.diputados.gob.mx/LeyesBiblio/pdf/LSS.pdf

Cámara de Diputados del H. Congreso de la Unión. (2024). *Ley del Impuesto sobre la Renta*
(última reforma publicada en el DOF el 1 de abril de 2024). https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf

Cámara de Diputados del H. Congreso de la Unión. (2025). *Ley Federal de Protección de Datos
Personales en Posesión de los Particulares*. https://www.diputados.gob.mx/LeyesBiblio/

Decreto por el que se reforman diversas disposiciones de la Ley Federal del Trabajo, en materia
de reducción de la jornada laboral. (2026, 1 de mayo). *Diario Oficial de la Federación*.

Instituto Nacional de Estadística y Geografía. (2026). *Unidad de Medida y Actualización
(UMA)*. https://www.inegi.org.mx/temas/uma/

Servicio de Administración Tributaria. (2026). *Anexo 8 de la Resolución Miscelánea Fiscal
para 2026: tarifas para el cálculo de pagos provisionales*. https://www.sat.gob.mx

Servicio de Administración Tributaria. (2024). *Guía de llenado del comprobante del recibo de
pago de nómina y su complemento* (versión 1.2, revisión E). https://www.sat.gob.mx

Servicio de Administración Tributaria. (2022). *Anexo 20: estándar del Comprobante Fiscal
Digital por Internet, versión 4.0*. https://www.sat.gob.mx

Comisión Nacional de los Salarios Mínimos. (2025). *Resolución que fija los salarios mínimos
generales y profesionales vigentes a partir del 1 de enero de 2026*. Diario Oficial de la
Federación.

*Las fuentes oficiales descargadas están en `escolar/fuentes_oficiales/`.*
