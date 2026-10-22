---
title: "Especificación de casos de uso"
subtitle: "Raya · Sistema de nómina · flujos principales, alternos y de excepción"
author: "Raya Software · Análisis: Claude Opus 5.5 (Anthropic)"
date: "21 de octubre de 2026 · Documento RS-NOM-04 · versión 1.0"
toc: true
---

# 1. Propósito

Cada caso de uso describe **una meta de un actor** y todos los caminos para alcanzarla o para
fallar con un mensaje claro. Los requerimientos (RF) y reglas (RN) citados están en RS-NOM-01;
los diagramas de casos de uso son U08a y U08b; los de secuencia, U11a a U11d.

**Nomenclatura de los flujos.** *FP* flujo principal; *FA-n* flujo alterno (otro camino que
también termina bien); *FE-n* flujo de excepción (el caso termina sin lograr la meta y el
sistema explica por qué). El paso donde se desvía se indica entre paréntesis.

![Figura U08a · Casos de uso: configuración, personal e incidencias](../diagramas/uml/U08a_casos_de_uso_personal.png)

![Figura U08b · Casos de uso: ciclo de nómina, timbrado y reportes](../diagramas/uml/U08b_casos_de_uso_nomina.png)

# 2. Actores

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

# 3. Configuración y acceso

## CU-01 Registrar empresa y su CSD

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

## CU-02 Iniciar sesión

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

## CU-02b Cambiar contraseña

**FP.** 1. El usuario escribe su contraseña actual y la nueva dos veces. 2. El sistema
comprueba la actual, valida la nueva (10 caracteres o más, con letras y números) y guarda su
hash. **FE-1** Actual incorrecta. **FE-2** Las nuevas no coinciden. **FE-3** La nueva no cumple
la política.

## CU-20 Recuperar contraseña con código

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

## CU-17 Administrar usuarios y roles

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

## CU-22 Administrar áreas, puestos y turnos

**FP.** RH (o el Proveedor al instalar) agrega áreas (clave y nombre), puestos (tabulador de
salario y riesgo) y turnos (tipo de jornada, horario y horas). **FE-1** Clave o nombre
repetido. **FE-2** Tabulador que empieza debajo del salario mínimo (art. 90 LFT). **FE-3**
Horas por encima del máximo de la jornada (8 diurna, 7 nocturna, 7.5 mixta; art. 61 LFT).

# 4. Personal

## CU-03 Dar de alta a un empleado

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

## CU-04 Consultar empleados

**FP.** RH, Dirección o Nóminas buscan por número, nombre, RFC o área; pueden incluir bajas.
La CLABE se muestra enmascarada (últimos cuatro dígitos).

## CU-05 Cambiar datos o salario

**FP.** 1. RH edita datos personales, área, puesto o turno. 2. Si cambió el salario, el sistema
exige el permiso de salarios, actualiza el contrato y agrega un renglón al historial con fecha
y motivo. **FE-1** El rol no tiene permiso de salarios (Nóminas). **FE-2** Datos inválidos.
Identidad (RFC, CURP, NSS) y tipo de contrato no se editan aquí.

## CU-06 Dar de baja a un empleado

**FP.** RH elige el motivo del catálogo; el sistema registra fecha y motivo, marca el contrato
como no vigente y el empleado deja de entrar a los cálculos. Nada se borra. **FE-1** El
empleado ya estaba de baja.

## CU-08 Cambiar la forma de pago

**FP.** El trabajador entrega un formato FP-01 nuevo; RH registra banco y CLABE (o efectivo) con
la evidencia. La cuenta anterior queda inactiva y se conserva. **FE-1** CLABE inválida o de
otro banco. **FE-2** Sin evidencia del consentimiento (art. 101 LFT).

# 5. Asistencia e incidencias

## CU-21 Importar el checador y proponer incidencias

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

## CU-09 Capturar una incidencia

**FP.** El supervisor elige trabajador (solo de sus áreas), tipo, fecha, cantidad y, si aplica,
monto o folio del IMSS. **FE-1** El trabajador no es de sus áreas. **FE-2** Cantidad no
positiva. **FE-3** Incapacidad sin folio.

## CU-10 Aprobar o rechazar una incidencia

**FP.** RH revisa la incidencia y la aprueba; solo las aprobadas entran al cálculo. **FA-1**
La rechaza con motivo obligatorio. **FE-1** Intenta aprobar una incidencia que él mismo
capturó (separación de funciones, regla en la base). **FE-2** Ya estaba revisada.

# 6. Ciclo de nómina

## CU-11 Calcular la prenómina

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

## CU-12 Autorizar o rechazar el pago

**FP.** Nóminas envía a autorización; Dirección revisa el resumen (empleados, percepciones,
deducciones, neto y costo) y autoriza. Los importes quedan congelados. **FA-1** Dirección
rechaza con motivo: el periodo regresa a Nóminas para corregir y recalcular. **FE-1** El
periodo no está en espera de autorización.

## CU-13 Generar la dispersión bancaria

**FP.** Con el periodo autorizado, el sistema genera un layout por banco y un listado de
efectivo, los guarda en el almacén y marca el periodo como pagado. **FE-1** El periodo no está
autorizado.

## CU-14 Timbrar los recibos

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

## CU-15 Entregar el recibo

**FP.** El sistema arma el correo con formato, el PDF y el XML, y lo entrega al trabajador. En
modo real lo envía por el servidor de correo; en modo de prueba lo deja en el buzón local. El
registro guarda el modo y a quién llegó. **FA-1** Redirección configurada: llega a la bandeja
de revisión. **FE-1** El servidor de correo no responde: el recibo queda timbrado y el correo
se marca con error para reenviarlo.

## CU-18 Cerrar el periodo

**FP.** Con todo timbrado, Nóminas cierra el periodo; desde ese momento la base rechaza
cualquier cambio a sus recibos y cualquier salto de estado, incluso del superusuario.

## CU-16 Consultar el costo por centro de costo

**FP.** Finanzas o Dirección eligen un periodo y ven, por área, trabajadores, neto, costo
patronal y costo total. **FA-1** Exporta a Excel.

## CU-19 Consultar mis recibos

**FP.** El empleado entra con su usuario y ve la lista de sus recibos timbrados; abre el PDF o
descarga el XML. *(Prioridad Debería; ver estado en RS-NOM-01, matriz de trazabilidad.)*
