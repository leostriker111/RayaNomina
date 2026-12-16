---
titulo: Raya 3.0
subtitulo: Cómo usar el sistema de nómina y qué tomamos en cuenta para calcularla
autor: Equipo Raya · 4NV40 Administración de Bases de Datos · UPIICSA
fecha: 16 de diciembre de 2026
---

# Instalar y abrir

## Qué es Raya 3.0

**Raya 3.0 es el sistema de nómina semanal de Teocintle Panadería**, una empresa ficticia de 40 empleados. Es la versión corregida con las observaciones del profesor: un modelo de datos de 17 tablas y una aplicación chica que hace tres cosas.

| Pestaña | Para qué sirve |
|---|---|
| Empleados | Buscar, filtrar, dar de alta, cambiar y dar de baja empleados |
| Puestos | Filtrar puestos y editar su tabulador y sus prestaciones |
| Nómina | Generar la nómina de una semana, ver cada pago con su explicación, sacar los recibos en PDF y marcarla como pagada |

**Lo que corre por dentro:** PostgreSQL guarda los datos y la aplicación está hecha en Python. Las pantallas se dibujaron con Pygubu Designer, un diseñador visual que genera el código de Tkinter.

- `raya.ui` guarda el diseño de las pantallas.
- `rayaui.py` es el código que genera el diseñador a partir de ese diseño.
- `raya.py` tiene lo que hace cada botón.
- `datos.py` tiene todo el SQL.
- `nomina.py` tiene el cálculo del pago.
- `recibo_pdf.py` dibuja el recibo en PDF.

> El documento Raya3_Correcciones.docx explica el modelo de datos, los diagramas y las 9 consultas. Este tutorial explica cómo se usa la aplicación.

## Instalar con un solo comando

**En la computadora donde se va a presentar, se abre PowerShell y se pega un solo comando.** El instalador revisa lo que falta, lo instala y deja todo listo en un par de minutos.

El repositorio es público, así que no hace falta ninguna cuenta:

```
irm https://raw.githubusercontent.com/leostriker111/RayaNomina/v3.1.0/raya3/instalar.ps1 | iex
```

**Qué hace el instalador, en orden:**

1. Si no hay Python, lo instala con winget.
2. Si no hay PostgreSQL, lo instala con scoop. Ninguno de los dos pide permisos de administrador.
3. Enciende PostgreSQL si está apagado.
4. Instala `psycopg` (para hablar con la base) y `reportlab` (para los recibos PDF).
5. Descarga el sistema a la carpeta `Raya3` del usuario.
6. Crea la base `raya3` con la panadería de demostración.
7. Deja en el escritorio dos accesos directos: **Raya 3.0** y **Raya 3.0 - documento**.

> Si PostgreSQL ya estaba instalado con el instalador oficial, el comando pide una sola vez la contraseña del usuario postgres. Se puede volver a correr cuantas veces se quiera: rehace la base desde cero.

## Abrir la app y lo que trae la demostración

**Se abre con doble clic en «Raya 3.0» del escritorio.** La ventana tiene tres pestañas arriba: Empleados, Puestos y Nómina.

La demostración ya trae datos para enseñar todo sin capturar nada:

- **40 empleados en 4 áreas:** Producción, Mostrador, Reparto y Administración.
- **Puestos** con tabulador (salario mínimo y máximo) y sus prestaciones.
- Empleados con varios nombres y con un solo apellido, para enseñar los **atributos compuestos**.
- Empleados que **cambiaron de puesto**. Su historial se conserva: E0002 y E0009.
- **La semana 49 de 2026 ya pagada**, con faltas, incapacidades, horas extra y descuentos.
- Incidencias capturadas en la semana 50, lista para **generarse en vivo** durante la presentación.

| Usuario (correo) | Rol | Contraseña |
|---|---|---|
| direccion@teocintle.example | DIRECCION | Direccion2026 |
| rh@teocintle.example | RH | RecursosH2026 |
| nominas@teocintle.example | NOMINAS | Nominas2026x |
| supervisor@teocintle.example | SUPERVISOR | Supervisor2026 |

> La app simple no pide entrar con usuario (el profesor pidió quitar esa parte). Los usuarios existen en el esquema de seguridad del modelo: la app trabaja a nombre de RH y la bitácora lo registra. Las contraseñas se guardan como hash Argon2id, nunca en texto.

# Cómo se usa

## Empleados: buscar y filtrar

**La pestaña Empleados es la primera tabla del CRUD.** Arriba están los filtros, a la izquierda la lista y a la derecha el formulario.

1. En **Nombre o número** se escribe parte del nombre o el número (por ejemplo `E0010` o `Laura`).
2. Se elige **Área**, **Puesto** o **Estatus** (ACTIVO, BAJA o TODOS). Los filtros se combinan.
3. Se presiona **Filtrar**. **Quitar filtros** regresa a la lista completa.

![Empleados filtrados por el área de Producción](capturas/02_empleados_filtro_produccion.png)

> El filtro se resuelve en la base con un solo SELECT. Cada filtro vacío se ignora, así que una sola consulta sirve para todas las combinaciones.

## Empleados: alta, cambio y baja

**Al hacer clic en un empleado de la lista, su información llena el formulario.**

- **Alta:** se presiona **Nuevo**, se llena el formulario y se presiona **Guardar**. Las fechas van como AAAA-MM-DD. El segundo apellido y el número interior son opcionales. Todo lo demás es obligatorio.
- **Cambio:** se elige al empleado, se corrige lo necesario y se presiona **Guardar**. Si se le cambia el puesto, **no se sobrescribe**: se cierra el renglón actual de su historial y se abre uno nuevo con la fecha de hoy.
- **Baja:** se elige al empleado y se presiona **Dar de baja**. No se borra: queda con estatus BAJA, su historial se cierra y sus pagos anteriores se conservan.

**La base revisa los datos aunque alguien se salte la app:** RFC y CURP con su formato, CLABE de 18 dígitos, nombres sin números, salario dentro del tabulador del puesto y un solo puesto abierto por empleado. Si algo no cumple, la app muestra el mensaje en español.

![Empleados: lista y formulario con el nombre y el domicilio compuestos](capturas/01_empleados.png)

## Puestos: tabulador y prestaciones

**La pestaña Puestos es la segunda tabla del CRUD.** Se filtra por nombre y por área.

1. Se elige un puesto de la lista: aparecen su área, su salario mínimo y máximo, y las prestaciones que otorga.
2. Para un puesto nuevo se presiona **Nuevo**. Para modificar uno, se elige y se cambia.
3. En **Prestaciones que otorga** se marcan las que aplican (por ejemplo, vales de despensa o premio de puntualidad).
4. Se presiona **Guardar**.

La lista dice cuántos empleados ocupan cada puesto **hoy**, sacado del historial.

![Puestos: área, tabulador y las prestaciones que otorga](capturas/03_puestos.png)

> El salario mínimo no puede ser mayor que el máximo: la base no lo deja guardar.

## Nómina: generar la semana

**La pestaña Nómina calcula el pago de todos los empleados de una semana con un botón.**

1. En **Semana** se elige la semana. Cada una dice su estado: *sin calcular*, *calculada* o *PAGADA*.
2. Se presiona **Generar nómina**. La app calcula a cada empleado activo esa semana y guarda su pago con el detalle.
3. La tabla muestra a cada empleado con sus días pagados, percepciones, deducciones y neto. Abajo aparecen los totales de la semana.

**Si una semana ya calculada se vuelve a generar**, por ejemplo porque se capturó una falta tarde, se borra el cálculo anterior y se hace de nuevo. No se duplica nada.

**Para la presentación:** se elige la semana 50 y se presiona Generar nómina. Salen los 40 pagos con sus faltas, incapacidades y horas extra ya tomadas en cuenta.

![Nómina de la semana 49: cada pago y el detalle con su explicación](capturas/04_nomina_semana49.png)

## Nómina: el detalle, los recibos PDF y marcar como pagada

**Al hacer clic en un pago, abajo aparece su detalle:** cada renglón con su importe y la cuenta que lo produjo. Así se le puede explicar a cualquier empleado de dónde sale cada peso.

- **Recibo PDF:** con un pago elegido, genera el recibo de ese empleado y lo abre.
- **Recibos de la semana:** genera un solo PDF con una hoja por empleado.
- **Marcar como pagada:** cierra la semana. Ya no se puede recalcular ni cambiar: la base lo impide con un trigger, aunque alguien intente modificarla directo en SQL.

El recibo trae los datos del empleado, el puesto y el área que tenía **esa semana**, las percepciones y deducciones lado a lado, el neto y la explicación de cada renglón. Si la semana todavía no está pagada, el pie lo dice: es una vista previa.

![El recibo PDF de un pago](capturas/05_recibo_pdf.png)

## Respaldo y reconstruir la base

**Todo lo que se hace en la app queda anotado en SQL.** Hay dos formas de volver a dejar la base como estaba.

| Qué | Qué guarda | Cómo se recupera |
|---|---|---|
| `bd/cambios_app.sql` | Cada alta, cambio, baja y nómina hecha desde la app, en orden, con fecha y usuario | `crear_base.ps1 -Demo -Cambios` |
| Botón **Respaldo .sql** | Toda la información de la empresa como INSERTs | `crear_base.ps1 -Respaldo archivo.sql` |

Los dos se probaron: se borró la base, se reconstruyó y quedó **idéntica, tabla por tabla**. Lo comprueban las pruebas automáticas.

> Las 25 pruebas automáticas se corren con `python -m pytest pruebas` dentro de la carpeta Raya3 (antes: `pip install pytest pypdf`). Vuelven a crear la base con la demostración.

## Guion de 5 minutos para presentar

**Un recorrido que enseña todo lo que pidió el profesor:**

1. **Empleados:** se filtra por área Producción. Luego se busca a E0040 (María de la Luz Guadalupe, cuatro nombres) y a E0039 (sin segundo apellido) para enseñar el nombre compuesto y el domicilio en 7 partes.
2. **Historial:** se abre a E0009, que pasó de Vendedor de mostrador a Panadero. Se explica que la relación área-puesto es directa y que el puesto del empleado se guarda como historial con fechas.
3. **Puestos:** se elige Panadero y se enseñan su tabulador y sus prestaciones.
4. **Nómina:** se elige la semana 50 y se presiona Generar nómina. Se elige un empleado con falta para enseñar cómo pierde su parte del séptimo día y el premio de asistencia.
5. **Recibo:** se presiona Recibo PDF y se enseña la explicación de cada renglón.
6. **Cierre:** se marca la semana como pagada y se intenta generarla otra vez. La base no lo permite.

# Qué tomamos en cuenta para generar la nómina

## La nómina en un vistazo

**El pago de cada empleado se calcula siempre en el mismo orden**, en un archivo aparte (`nomina.py`) que no toca la base ni la pantalla. Recibe números y regresa números, así se puede probar con casos hechos a mano.

| Paso | Qué se calcula | De dónde sale |
|---|---|---|
| 1 | Días pagados | 7 días menos las ausencias, cada una con su parte del séptimo día (art. 69 y 72 LFT) |
| 2 | Sueldo | Salario diario × días pagados |
| 3 | Horas extra | Las primeras 9 al doble y las demás al triple (art. 67 y 68 LFT) |
| 4 | Prestaciones | Las que otorga el puesto; algunas se pierden con una falta |
| 5 | ISR | Tarifa del SAT llevada a 7 días, menos el subsidio para el empleo (art. 96 LISR) |
| 6 | IMSS | La parte del trabajador sobre su salario base de cotización |
| 7 | Cuota sindical | 1 % del sueldo, solo a sindicalizados |
| 8 | Descuentos | INFONAVIT, FONACOT o préstamo; nunca dejan el neto en negativo |

**Neto = percepciones − deducciones.** Cada renglón se guarda con su **explicación**: la cuenta escrita con sus números.

> **Todo el dinero va en Decimal, nunca en float.** Con float, 0.1 + 0.2 da 0.30000000000000004. Los importes se redondean a centavos, con la mitad hacia arriba, como lo hace el SAT.

## Quién entra en la semana y con qué puesto

**Entran a la nómina los empleados que tenían contrato en algún día de la semana:** los que ingresaron antes del domingo y no se dieron de baja antes del lunes.

- **El puesto es el del historial en esas fechas, no el de hoy.** Si alguien cambió de puesto después, su pago de semanas anteriores no cambia. Lo mismo vale para el recibo PDF y para la consulta de nómina por área.
- **Las prestaciones salen de su puesto:** si el puesto otorga vales de despensa, el empleado los recibe.
- **Las incidencias de la semana** se suman por empleado: faltas, días de incapacidad y horas extra.
- **Los descuentos** que se aplican son los que estaban vigentes en esa semana.

**Cada semana es un PERIODO** con número ISO, fechas de lunes a domingo, fecha de pago y estado (CALCULADO o PAGADO). Cada empleado tiene un PAGO por periodo y cada pago tiene su DETALLE, un renglón por concepto.

## Días pagados: el séptimo día

**Por 6 días de trabajo se pagan 7** (art. 69 y 72 de la Ley Federal del Trabajo). Por eso cada día que no se trabaja se lleva también su parte del séptimo día: 7/6 = 1.1667 días.

| Caso | Cuenta | Días pagados |
|---|---|---|
| Semana completa | 7 | 7.0000 |
| 1 falta | 7 − 1 × 7/6 | 5.8333 |
| 2 días de incapacidad | 7 − 2 × 7/6 | 4.6667 |
| Entró el miércoles | 7 − 2 × 7/6 (lunes y martes sin contrato) | 4.6667 |

- **Faltas:** no se pagan, y además quitan las prestaciones que piden asistencia (premio de asistencia y de puntualidad).
- **Incapacidad:** esos días los paga el IMSS, no la empresa, así que tampoco entran al sueldo. Pero no cuentan como falta: el empleado conserva sus premios.
- **Alta a media semana:** los días hábiles antes de su ingreso se descuentan igual que una ausencia. Una prueba automática lo comprueba con un empleado que entra un miércoles.

## Percepciones: sueldo, horas extra y prestaciones

**Sueldo = salario diario × días pagados.** El salario diario tiene que estar dentro del tabulador del puesto: la base no acepta otro.

**Horas extra:** la hora vale el salario diario entre 8.

- Las **primeras 9 horas** de la semana se pagan **al doble**.
- **Las que pasan de 9** se pagan **al triple**.
- **Parte exenta de ISR (art. 93-I LISR):** la mitad de las horas dobles, hasta 5 UMA. Si el empleado gana el salario mínimo, todas las dobles están exentas. Las triples siempre se gravan.

**Prestaciones:** cada una tiene su forma de cálculo.

| Forma | Ejemplo | Cuenta |
|---|---|---|
| Porcentaje del sueldo | Premio de puntualidad 10 % | 10 % × sueldo |
| Monto fijo | Vales de despensa | $150.00 a la semana |
| Requiere asistencia | Premio de asistencia | Se pierde con una falta |

> Las prestaciones son una entidad aparte (PRESTACION) unida a PUESTO por PUESTO_PRESTACION: muchos puestos otorgan muchas prestaciones. Cada una apunta a su CONCEPTO de nómina.

## ISR y subsidio para el empleo

**El ISR se calcula sobre lo gravado:** las percepciones menos su parte exenta.

1. **La tarifa del SAT es mensual** (art. 96 LISR, Anexo 8 de la RMF 2026). Para una semana, cada límite y cada cuota fija se multiplican por 7/30.4.
2. Se busca el renglón de la tarifa donde cae lo gravado.
3. **ISR = cuota fija + (gravado − límite inferior) × tasa del renglón.**
4. **Subsidio para el empleo:** 15.02 % de la UMA mensual llevado a la semana, unos $123.34. Solo aplica si el ingreso del mes no pasa de $11,492.66.
5. **ISR a retener = ISR − subsidio**, nunca menos de cero. Desde 2024 el subsidio solo reduce el ISR: ya no se le paga al trabajador.

| Valor de 2026 | Cantidad | Fuente |
|---|---|---|
| Salario mínimo | $315.04 diarios | CONASAMI |
| UMA diaria | $117.31 | INEGI |
| UMA mensual | $3,566.22 | INEGI |
| Días por mes (SAT) | 30.4 | RMF |

> Estos valores están juntos al principio de `nomina.py`. Cuando cambien el próximo año, se cambian en ese único lugar.

## IMSS: el salario base de cotización

**El IMSS no se calcula sobre el salario diario sino sobre el salario base de cotización (SBC)**, que integra las prestaciones de ley.

1. **Factor de integración** = 1 + (15 días de aguinaldo + días de vacaciones × 25 % de prima vacacional) / 365.
2. **Días de vacaciones** según la antigüedad (art. 76 LFT): 12 el primer año, 2 más cada año hasta 20 al quinto, y después 2 más cada 5 años.
3. **SBC = salario diario × factor**, con un tope de 25 UMA.
4. **Cuota del trabajador** = SBC × 2.375 % × días pagados. Ese 2.375 % suma enfermedad y maternidad en dinero (0.25), gastos médicos de pensionados (0.375), invalidez y vida (0.625) y cesantía y vejez (1.125).
5. **Excedente:** si el SBC pasa de 3 UMA, sobre lo que pase se cobra además 0.40 %.

## Cuota sindical y descuentos

**Cuota sindical:** 1 % del sueldo, solo a los empleados marcados como sindicalizados (art. 110-VI LFT).

**Descuentos fijos:** INFONAVIT, FONACOT o préstamo de la empresa, cada uno con su monto semanal y sus fechas de vigencia.

- Se cobran **en orden y mientras alcance**.
- **El neto nunca queda negativo:** si un descuento no cabe completo, se cobra lo que alcanza y la explicación lo dice («solo alcanzó X de Y»).

> Este caso tiene su propia prueba automática: un descuento enorme contra un sueldo chico deja el neto en cero, no en negativo.

## Reglas que cuida la base

**Las reglas importantes no viven solo en la app: las cuida PostgreSQL**, así que valen aunque alguien escriba directo en la base.

| Regla | Cómo se cuida |
|---|---|
| Una semana pagada ya no cambia | Trigger `proteger_semana_pagada`: rechaza cualquier INSERT, UPDATE o DELETE en sus pagos |
| Recalcular no duplica | Se borra el cálculo anterior de esa semana en la misma transacción |
| Todo o nada | Cada operación va en una transacción: si algo falla a la mitad, se deshace completa |
| Una incidencia por día y tipo | Entidad débil de EMPLEADO: su llave es (empleado, fecha, tipo) |
| Un solo puesto abierto | Índice único parcial en OCUPACION donde fecha_fin es nula |
| Quién hizo cada cambio | Trigger de bitácora con el usuario y el antes y después; no anota los UPDATE que no cambian nada |
| La app no ve contraseñas | El rol `raya_app` no tiene permiso de leer los hashes |

## Ejemplo completo: Laura Flores, semana 49

**E0010, panadera de Producción, sindicalizada, salario de $450.00 diarios.** La semana 49 de 2026 trabajó completa y metió 11 horas extra.

| Renglón | Cuenta | Importe |
|---|---|---|
| Sueldo | 450.00 × 7 días | $3,150.00 |
| Horas extra dobles | 9 h × (450 / 8) × 2 (exento: la mitad, 506.25) | $1,012.50 |
| Horas extra triples | 2 h × (450 / 8) × 3 | $337.50 |
| Premio de asistencia | 10 % del sueldo | $315.00 |
| Premio de puntualidad | 10 % del sueldo | $315.00 |
| Vales de despensa | Monto fijo | $150.00 |
| **Total percepciones** |  | **$5,280.00** |
| ISR | Gravado 4,773.75: 427.56 + (4,773.75 − 4,037.35) × 21.36 %; sin subsidio | $584.86 |
| IMSS | SBC 475.27 × 2.375 % + excedente 123.34 × 0.40 %, × 7 días | $82.47 |
| Cuota sindical | 1 % de 3,150.00 | $31.50 |
| **Total deducciones** |  | **$698.83** |
| **Neto a pagar** | 5,280.00 − 698.83 | **$4,581.17** |

**Por qué no tiene subsidio:** su ingreso del mes rebasa los $11,492.66. **Por qué su SBC es 475.27:** por su antigüedad le tocan 22 días de vacaciones, así que el factor es 1 + (15 + 22 × 0.25) / 365 = 1.0562.

> Estos mismos números salen en la pestaña Nómina, en el detalle del pago, y en su recibo PDF.
