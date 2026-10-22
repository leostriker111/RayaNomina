---
title: "Manual de usuario"
subtitle: "Raya · Sistema de nómina · versión 1.0"
author: "Raya Software · Redacción: Claude Opus 5.5 (Anthropic)"
date: "21 de octubre de 2026 · Documento RS-NOM-07 · versión 1.0"
toc: true
---

# 1. Antes de empezar

## 1.1 Qué es Raya

Raya lleva la nómina completa de la empresa: el registro del personal, las incidencias de
asistencia, el cálculo con apego a la ley vigente, la autorización de Dirección, el archivo de
pago para el banco, el comprobante fiscal (CFDI) de cada trabajador y la entrega del recibo por
correo.

## 1.2 Cómo entrar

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

## 1.3 Qué ve cada rol

| Rol | Opciones del menú |
|---|---|
| Proveedor (soporte) | Inicio, Configuración |
| Dirección | Inicio, Empleados, Nómina (autorizar), Reportes, Configuración (usuarios) |
| Recursos Humanos | Inicio, Empleados, Incidencias, Configuración (catálogos) |
| Nóminas | Inicio, Empleados (consulta), Nómina, Reportes |
| Supervisor | Inicio, Incidencias (solo de sus áreas) |
| Finanzas | Inicio, Reportes |
| Empleado | Inicio, Mis recibos |

# 2. Proveedor: puesta en marcha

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

# 3. Dirección General

## 3.1 Inicio

Las tarjetas muestran plantilla activa, periodos sin cerrar, incidencias por aprobar,
contratos por vencer y el costo del último periodo (Figura M4).

![Figura M4 · Inicio de Dirección](capturas/02_inicio_direccion.png)

## 3.2 Autorizar o rechazar una nómina

1. Entre a **Nómina** y elija el periodo marcado **EN_AUTORIZACION**.
2. Revise el resumen (empleados, percepciones, deducciones, neto y costo) y, si quiere, el
   desglose de cualquier recibo (Figura M5).
3. Pulse **Autorizar**. Si algo no cuadra, pulse **Rechazar** y escriba el motivo: el periodo
   regresa a Nóminas.

![Figura M5 · Autorización de Dirección](capturas/07_autorizacion_direccion.png)

## 3.3 Usuarios

En **Configuración › 4 · Usuarios** puede crear usuarios, restablecer contraseñas (genera una
temporal nueva) y desactivar o reactivar cuentas (Figura M6). Ningún usuario se borra.

![Figura M6 · Administración de usuarios](capturas/13_configuracion_usuarios.png)

# 4. Recursos Humanos

## 4.1 Catálogos

En **Configuración › 3 · Áreas, puestos y turnos** agregue los centros de costo, los puestos
con su tabulador y los turnos con su horario (Figura M7). El sistema no acepta un tabulador
debajo del salario mínimo ni un turno con más horas de las que permite su jornada.

![Figura M7 · Catálogos](capturas/12_configuracion_catalogos.png)

## 4.2 Empleados: alta, consulta, cambio y baja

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

## 4.3 Aprobar incidencias

En **Incidencias** marque **Solo pendientes de aprobar**, seleccione cada una y pulse
**Aprobar** o **Rechazar** con motivo (Figura M11). No puede aprobar una incidencia que usted
mismo capturó.

![Figura M11 · Incidencias](capturas/05_incidencias_rh.png)

# 5. Supervisor

## 5.1 Registro de asistencia con escáner QR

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

## 5.2 Capturar una incidencia a mano

Pulse **+ Capturar**, elija al trabajador (solo aparecen los de sus áreas), el tipo, la fecha
y la cantidad. Una incapacidad requiere el folio del IMSS.

# 6. Nóminas

## 6.1 Abrir el periodo

Pulse **Siguiente semana** o **Siguiente quincena**: Raya abre el periodo que sigue al último
(la semana se paga el sábado; la quincena, su último día). Para el aguinaldo o la PTU pulse
**Aguinaldo o PTU**, elija el tipo, la fecha de pago y, para la PTU, el monto a repartir (el
10 % de la renta gravable de la empresa). Estas nóminas extraordinarias incluyen a todo el
personal, semanal y quincenal, y siguen los mismos pasos: calcular, autorizar, dispersar,
timbrar y cerrar.

## 6.2 Calcular

1. En **Nómina**, elija el periodo abierto y pulse **Calcular** (Figura M13).
2. Revise los avisos (horas de más, descuentos diferidos) y el desglose de cada recibo: cada
   renglón muestra su fórmula.
3. Si hace falta corregir, ajuste los datos y pulse **Recalcular**.
4. Pulse **Enviar a autorización**.

![Figura M13 · Periodo calculado y desglose de un recibo](capturas/06_nomina_periodo_y_desglose.png)

## 6.3 Pagar, timbrar y cerrar

1. Con el periodo **AUTORIZADO**, pulse **Dispersar**: se generan los archivos para cada banco
   y el listado de efectivo.
2. Pulse **Timbrar** y escriba la contraseña de la llave del CSD. Cada recibo se sella, se
   timbra, se guarda en PDF y XML y se envía por correo.
3. Si el proveedor de timbrado rechaza algún recibo, corrija el dato y vuelva a timbrar: solo se
   procesan los pendientes.
4. Pulse **Cerrar**. Un periodo cerrado ya no puede modificarse.

# 7. Finanzas

En **Reportes** elija el periodo para ver el costo por centro de costo y pulse **Exportar a
Excel** (Figura M14).

![Figura M14 · Reporte de costo por área](capturas/08_reportes_finanzas.png)

# 8. Empleado

Al entrar ve su último pago (Figura M15). En **Mis recibos** abre el PDF o guarda el XML de
cualquier recibo de los últimos cinco años (Figura M16).

![Figura M15 · Inicio del empleado](capturas/16_inicio_empleado.png)

![Figura M16 · Mis recibos](capturas/17_mis_recibos.png)

# 9. Soporte

| Problema | Solución |
|---|---|
| La aplicación no abre o no se conecta | Ejecute `Raya.exe --diagnostico` desde la carpeta de instalación y envíe a soporte el archivo `%LOCALAPPDATA%\Raya\diagnostico.txt` |
| Cambiar servidor de base de datos, almacén o correo | Editar `%LOCALAPPDATA%\Raya\raya.ini` (menú Inicio › Raya › Configuración) |
| Enviar correos reales | Activar la sección `[correo]` de `raya.ini` con el servidor SMTP y una contraseña de aplicación |
| Respaldo | Copiar la carpeta del almacén y respaldar ambas bases con `pg_dump` |
