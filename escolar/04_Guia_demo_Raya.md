---
title: "Demostración de Raya, pantalla por pantalla"
subtitle: "Alta de un trabajador, una incidencia, el cálculo de la nómina y su autorización, con tres roles distintos"
author: "Claude Opus 5.5 (Anthropic) · para Leonardo Aguayo Lemus · 4NV40 Administración de Bases de Datos, UPIICSA-IPN"
date: "28 de octubre de 2026 · Documento escolar E-04"
toc: true
---

# 1. Antes de empezar

**Qué es esta guía.** Es el recorrido de una demostración real hecha el 28 de octubre de
2026 sobre la empresa de prueba (Teocintle Panadería, 40 trabajadores). Cada captura es de
ese recorrido, en el orden en que se hizo, para que se pueda repetir igual frente al grupo.

**Lo que tiene que estar encendido.** PostgreSQL no arranca solo en la mini PC. Si Raya dice
que no se puede conectar, en una terminal:

```
pg_ctl -D "$env:PGDATA" start
```

Luego se abre Raya con doble clic en `correr.bat` (en la carpeta del proyecto) o desde el
menú Inicio si se instaló con el instalador.

**Los usuarios.** Cada rol entra con su correo y contraseña de prueba, que están en
`CONTRASENAS_DE_PRUEBA.md`. En la demostración se usan tres: **Recursos Humanos**
(rh@teocintle.example), **Nóminas** (nominas@teocintle.example) y **Dirección**
(direccion@teocintle.example). Usar tres roles no es adorno: muestra que cada persona solo
ve y hace lo que le toca.

**El recorrido completo.**

| Parte | Rol | Qué se muestra |
|---|---|---|
| 2 | Recursos Humanos | Alta de una trabajadora con contrato, salario y forma de pago |
| 3 | Recursos Humanos | Captura de una incidencia y la regla de que nadie aprueba lo suyo |
| 4 | Nóminas | Un recibo ya pagado, desglosado, y el cálculo de la semana siguiente |
| 5 | Dirección | La autorización del pago y el reporte por centro de costo |

# 2. Recursos Humanos: dar de alta a una trabajadora

**Paso 1. Entrar.** La pantalla de inicio pide correo y contraseña. La contraseña no se
guarda en la base: se guarda su huella Argon2id, de la que no se puede sacar la contraseña.

![Inicio de sesión de Raya](demo/capturas/raya_01_inicio_sesion.png){width=80%}

**Paso 2. El inicio de RH.** Lo primero que ve Recursos Humanos son cuatro indicadores:
trabajadores activos, periodos sin cerrar, incidencias por aprobar y contratos por vencer en
los próximos 15 días. El menú de la izquierda solo trae lo que este rol puede abrir
(Empleados, Incidencias, Configuración); la nómina no aparece.

![Inicio de Recursos Humanos](demo/capturas/raya_02_inicio_rh.png){width=100%}

**Paso 3. La lista de empleados.** En *Empleados* están los 40 trabajadores con su número,
RFC, área, puesto, salario diario y tipo de contrato. El buscador filtra por nombre, número,
RFC o área.

![Lista de empleados](demo/capturas/raya_03_empleados.png){width=100%}

**Paso 4. Nuevo empleado, datos personales.** Con *+ Nuevo empleado* se abre el formulario
en tres pestañas. En la demostración se dio de alta a **Lucía Ortega Navarro (T0041)**. El
RFC, la CURP y el NSS se revisan con su **dígito verificador**: si alguien se equivoca en un
solo carácter, el último dígito ya no cuadra y Raya no deja guardar (igual que el último
número de una tarjeta de crédito).

![Alta: datos personales](demo/capturas/raya_04_alta_datos_personales.png){width=75%}

**Paso 5. Puesto y contrato.** Área (Sucursal Centro), puesto (Vendedor de mostrador),
turno, fecha de ingreso, tipo de contrato según el artículo 35 de la LFT (01, tiempo
indeterminado), salario diario (350.00) y periodicidad (semanal). Si el salario fuera menor
al mínimo vigente, no se guarda.

![Alta: puesto y contrato](demo/capturas/raya_05_alta_puesto_contrato.png){width=75%}

**Paso 6. Forma de pago.** La elige el trabajador, no el patrón (artículo 101 de la LFT):
transferencia a BBVA con su CLABE de 18 dígitos, que también trae dígito verificador. La
evidencia del consentimiento (el formato FP-01 firmado) se llena sola con la fecha del día.

![Alta: forma de pago](demo/capturas/raya_06_alta_forma_de_pago.png){width=75%}

**Paso 7. Guardar.** Un solo botón guarda cuatro cosas a la vez: el empleado, su contrato,
su salario (en el historial) y su forma de pago. Si una falla, no se guarda ninguna; así
nunca queda un trabajador a medias.

![Alta guardada](demo/capturas/raya_07_alta_guardada.png){width=80%}

**Paso 8. Comprobar.** La lista ya dice *41 empleados* y el buscador encuentra a Lucía.

![La trabajadora nueva en la lista](demo/capturas/raya_08_empleada_en_lista.png){width=100%}

# 3. Recursos Humanos: una incidencia y quién la aprueba

**Paso 9. Las incidencias.** Una incidencia es algo que cambia el pago: faltas, retardos,
horas extra, incapacidades, comisiones por venta. Las capturan los supervisores (o se
importan del escáner del checador) y RH las aprueba.

![Lista de incidencias](demo/capturas/raya_09_incidencias.png){width=100%}

**Paso 10. Capturar.** Con *+ Capturar* se registraron 3 horas extra de Regina Torres por
el pedido de pan de muerto.

![Capturar una incidencia](demo/capturas/raya_10_capturar_incidencia.png){width=55%}

**Paso 11. Queda CAPTURADA.** Entra en naranja, todavía sin efecto en el pago.

![La incidencia capturada](demo/capturas/raya_11_incidencia_capturada.png){width=100%}

**Paso 12. Nadie aprueba lo que capturó.** Al intentar aprobarla con el mismo usuario, Raya
lo impide. Es la **separación de funciones**: quien registra un hecho que cuesta dinero no
puede ser quien lo autoriza. La regla no vive solo en la pantalla: la base de datos tiene un
`CHECK (revisada_por <> capturada_por)` que la rechaza aunque alguien intente saltarse la
aplicación.

![No se puede aprobar lo propio](demo/capturas/raya_12_no_aprueba_lo_propio.png){width=100%}

# 4. Nóminas: el recibo y el cálculo

**Paso 13. El inicio de Nóminas.** Con *Cerrar sesión* se entra como Nóminas. Su inicio
agrega el costo del último periodo, y su menú ya trae *Nómina* y *Reportes*.

![Inicio de Nóminas](demo/capturas/raya_13_inicio_nominas.png){width=100%}

**Paso 14. Un recibo desglosado.** En la semana 42 (ya cerrada y timbrada), al elegir a un
trabajador se ve cómo se calculó cada renglón: sueldo (600 × 7 días), premios de asistencia
y puntualidad, vales, fondo de ahorro, cuota sindical, IMSS, ISR con su tarifa, y abajo lo
que le cuesta a la empresa (cuotas patronales, INFONAVIT, impuesto sobre nómina). Ningún
número aparece sin decir de dónde salió.

![Recibo desglosado](demo/capturas/raya_14_recibo_desglosado.png){width=100%}

**Paso 15. Calcular la semana 43.** Se elige el periodo abierto y *Calcular*. Raya arma la
prenómina de 35 recibos con las incidencias aprobadas. Lucía no aparece, y está bien: entró
el 28 de octubre y la semana 43 va del 19 al 25.

![Prenómina calculada](demo/capturas/raya_15_prenomina_calculada.png){width=100%}

Después, *Enviar a autorización*: el periodo pasa a EN_AUTORIZACION y Nóminas ya no puede
recalcularlo.

# 5. Dirección: autorizar y ver el costo

**Paso 16. Autorizar.** Dirección ve la prenómina enviada con los botones *Rechazar* y
*Autorizar pago*. Rechazar pide el motivo, que Nóminas verá.

![Dirección revisa la prenómina](demo/capturas/raya_16_direccion_autoriza.png){width=100%}

**Paso 17. Pago autorizado.** Antes de autorizar, Raya avisa que los recibos ya no se podrán
recalcular. Después de este paso Nóminas dispersa el pago al banco y timbra los CFDI (el
timbrado pide la contraseña del certificado de prueba, `12345678a`).

![Pago autorizado](demo/capturas/raya_17_pago_autorizado.png){width=100%}

**Paso 18. El costo por centro de costo.** *Reportes* reparte la semana entre planta,
reparto y las tres sucursales: lo que pide Finanzas. Se puede exportar a Excel.

![Reporte por centro de costo](demo/capturas/raya_18_reportes.png){width=100%}

# 6. Cómo quedó la base y cómo volver a empezar

Después de esta demostración la base quedó así:

| Qué | Estado |
|---|---|
| Lucía Ortega Navarro (T0041) | Dada de alta, con contrato, salario y cuenta BBVA |
| Horas extra de Regina Torres (28/10) | CAPTURADA, sin aprobar |
| Semana 43/2026 | AUTORIZADO, falta dispersar y timbrar |
| Martín Salazar Rojas (T0042), Sucursal Atlixco, puesto Repostero | Dados de alta con SQL desde DataGrip (guía E-06) |

Para repetir la demostración desde cero, con las dos nóminas ya pagadas y nada de lo de hoy:

```
.\herramientas\reconstruir_demo.ps1
```
