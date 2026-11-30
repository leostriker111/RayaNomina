---
titulo: Guía de uso de Raya 2.0
subtitulo: La semana completa, rol por rol, con capturas y los usuarios de prueba
autor: Para Leonardo Aguayo Lemus
fecha: diciembre de 2026
---

# Antes de empezar

## Usuarios y contraseñas

**Copie y pegue directo de estos recuadros.** Son de la demostración; en la base solo está su hash.

| Rol | Para qué entrar con él |
|---|---|
| Dirección | autorizar o rechazar la semana |
| Recursos Humanos | empleados, descuentos y revisar incidencias |
| Nóminas | abrir, calcular y pagar la semana |
| Supervisión | capturar incidencias |
| Empleado | ver sus recibos |

```
direccion@teocintle.example
Direccion2026
```

```
rh@teocintle.example
RecursosH2026
```

```
nominas@teocintle.example
Nominas2026x
```

```
supervisor@teocintle.example
Supervisor2026
```

```
luis.jimenez5@teocintle.example
Empleado2026
```

> Otros dos empleados con acceso: laura.flores10@teocintle.example y silvia.rodriguez18@teocintle.example (gana el salario mínimo), los dos con la contraseña Empleado2026. Base de datos: usuario raya_app, contraseña raya_app_2026.

## Instalar o reinstalar en la laptop

**Un comando borra la versión anterior y deja todo listo.** Abra PowerShell (no hace falta como administrador), asegúrese de tener `gh` con su sesión (`gh auth status`) y PostgreSQL encendido, y pegue:

```
iex ((gh api -H "Accept: application/vnd.github.raw" "repos/leostriker111/RayaNomina/contents/herramientas/reinstalar.ps1?ref=v2.0.0") -join "`n")
```

Hace seis pasos y los va diciendo: cierra Raya y brModelo, desinstala la versión vieja, borra las bases `nomina`, `nomina_acceso` y `raya`, baja el instalador de GitHub, crea la base con la demostración y registra el MCP de brModelo en Claude Code. Si PostgreSQL pide la contraseña de `postgres`, la pregunta ahí mismo.

Al terminar quedan dos accesos en el escritorio: **Raya** y **brModelo CASE**.

> Para volver a dejar la demostración como nueva sin reinstalar: `& "$env:LOCALAPPDATA\Programs\Raya\herramientas\crear_base.ps1" -Demo -CarpetaBd "$env:LOCALAPPDATA\Programs\Raya\bd"`

## Entrar

**Correo y contraseña; Enter también entra.** Tras 5 intentos fallidos la cuenta se bloquea 15 minutos. Si olvida la contraseña, «Olvidé mi contraseña» le pide el correo, le "manda" un código de 6 dígitos a la carpeta `salidas\buzon` (en la instalación: `%LOCALAPPDATA%\Raya\salidas\buzon`, un archivo .eml) y después la contraseña nueva.

![Inicio de sesión](capturas/01_inicio_de_sesion.png)

# La semana, rol por rol

## Inicio: en qué paso vamos

**Lo primero que ve cada quien es la semana en curso, sus cuatro pasos y qué le toca hacer.** El botón de la derecha lo lleva a la pantalla donde se hace.

![Inicio con el rol Nóminas](capturas/02_inicio_nominas.png)

## 1. Supervisión captura incidencias

**Entre como supervisor → Incidencias.** Elija al empleado, el tipo y la cantidad, y «Capturar».

- **Falta:** días hábiles completos (0 a 6). Cada falta descuenta 7/6 de día: el día y su parte del domingo.
- **Incapacidad:** días naturales (0 a 7), con el mismo descuento proporcional.
- **Horas extra:** horas de la semana. Las primeras 9 se pagan dobles y el resto triples.

Si se equivoca, capture otra vez el mismo tipo: se corrige y queda por revisar. Solo puede borrar las que usted capturó y nadie ha revisado.

![Incidencias vistas por el supervisor](capturas/06_incidencias_supervisor.png)

## 2. RH revisa

**Entre como RH → Incidencias.** Seleccione un renglón y «Aprobar» o «Rechazar» (el rechazo pide el motivo). Si intenta aprobar una que usted mismo capturó, el sistema no lo deja: debe revisarla otra persona.

![Incidencias para RH](capturas/07_incidencias_rh.png)

## 3. Nóminas calcula

**Entre como Nóminas → Nómina semanal → «Calcular».** Si queda alguna incidencia por revisar, le avisa y no calcula. Al terminar muestra los avisos (por ejemplo, un descuento que no cupo en el neto). Doble clic en un recibo, o «Ver recibo», muestra cada renglón con la cuenta que se hizo, y «Abrir PDF».

Mientras está calculada se puede «Reabrir para corregir» (vuelve a abierta y borra los recibos) o «Volver a calcular».

![Nómina semanal](capturas/08_nomina_semanas.png)

## El recibo explicado

**Cada peso del recibo dice de dónde salió.** Por ejemplo: 9 horas dobles de un panadero de 450 al día son 9 × (450 / 8) × 2 = 1,012.50, de las que la mitad está exenta de ISR.

![Detalle de un recibo](capturas/09_detalle_recibo.png)

## 4. Dirección autoriza

**Entre como Dirección → Nómina semanal.** Revise el renglón «Por área» y los recibos; «Autorizar» (pide confirmar el total) o «Rechazar» con un motivo que verá Nóminas en Inicio. Una vez autorizada, la base ya no deja cambiar ningún recibo.

![Inicio con el rol Dirección](capturas/10_inicio_direccion.png)

## 5. Nóminas paga y timbra

**Nóminas → Nómina semanal → «Pagar y timbrar».** Cada recibo recibe su UUID, se generan los PDF (`salidas\recibos\AAAA-SS`), un archivo por banco con las transferencias (`salidas\banco`) y un correo por empleado con su PDF (`salidas\buzon`). «Abrir carpeta de recibos» lo lleva ahí. Después ya puede «Abrir la siguiente semana».

## 6. El empleado ve su recibo

**Entre como empleado → Mis recibos → doble clic.** Solo aparecen semanas ya pagadas.

# Lo demás

## Empleados y descuentos

**RH → Empleados.** Buscar por nombre, número o RFC; «Nuevo empleado» abre el formulario. El sistema revisa el RFC, la CURP, el dígito verificador del NSS y de la CLABE, y avisa si el salario queda fuera del tabulador del puesto. Con un empleado elegido: Editar, Dar de baja (nunca se borra; sus descuentos se cancelan), Descuentos y Dar acceso al sistema (muestra una contraseña temporal una sola vez).

![Empleados](capturas/03_empleados_rh.png)

## El formulario de alta

![Formulario de empleado](capturas/04_formulario_empleado.png)

## Descuentos fijos

**INFONAVIT, FONACOT o préstamo, con su monto por semana y, si aplica, el total.** El saldo no se teclea: es el total menos lo cobrado en semanas pagadas. Un préstamo se apaga solo al llegar a cero.

![Descuentos de un empleado](capturas/05_descuentos.png)

## Consultas

**Doce preguntas frecuentes con su SQL a la vista.** Elija una, lea para qué sirve y «Ejecutar».

![Consultas](capturas/11_consultas.png)

# brModelo edición CASE

## Abrir el modelo y convertirlo

**Abra brModelo CASE → Archivo → Abrir → `modelos\raya_conceptual.xml`** (en la instalación, dentro de `%LOCALAPPDATA%\Programs\brModeloCASE`). Luego **Diagrama → Comandos → Convertir a lógico automáticamente**: crea el modelo relacional y muestra la lista de decisiones y conflictos resueltos.

![El modelo conceptual en brModelo](capturas/12_brmodelo_conceptual.png)

## Generar código y revisar

**Con el diagrama lógico al frente: Diagrama → Comandos.** Ahí están *Generar código*, *Convertir a modelo NoSQL (MongoDB)* y *Revisar el modelo*. Dentro de *Generar código* va primero *Script SQL (DDL) para…*, con 21 manejadores en orden alfabético, los mismos de SAP PowerDesigner: de Amazon Redshift a Teradata, más ANSI genérico. Después vienen Python y el diccionario de datos. Cada script empieza con una lista «REVISAR antes de ejecutar» con lo que ese manejador no tiene y cómo se resolvió. Cada resultado sale en una ventana con botones para copiar y guardar.

![Los comandos nuevos](capturas/13_brmodelo_menu_comandos.png)

## Que Claude maneje brModelo (MCP)

**Con el MCP registrado, en Claude Code puede pedir cosas como:** "abre el modelo conceptual de Raya en brModelo, conviértelo a lógico y genérame el script para SQL Server". Las herramientas del MCP son: estado, abrir, cambiar_a, convertir_a_logico, leer_modelo, revisar_modelo, generar_sql, generar_nosql, generar_python, diccionario_de_datos, guardar_imagen y guardar. Si brModelo está cerrado, el MCP lo abre.
