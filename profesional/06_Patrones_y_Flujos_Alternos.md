---
title: "Registro de patrones y de flujos alternos"
subtitle: "Raya · Sistema de nómina"
author: "Raya Software · Claude Opus 5.5 (Anthropic)"
date: "21 de octubre de 2026 · Documento RS-NOM-06 · versión 1.0"
toc: true
---

# 1. Propósito

Este registro deja por escrito **qué soluciones conocidas se usaron y dónde** (patrones), y
**todo lo que puede salir distinto al camino feliz** (flujos alternos y de excepción), con el
lugar del código que lo atiende y la prueba que lo comprueba. Sirve para mantener el sistema
sin redescubrir por qué se hizo cada cosa.

# 2. Patrones de diseño de software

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

# 3. Patrones de diseño de datos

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

# 4. Patrones de interfaz

| Patrón | Pantalla | Fuente de inspiración |
|---|---|---|
| Menú lateral por rol | Todas | SAP Fiori: *launchpad* |
| Tarjetas de indicadores | Inicio | Fiori: *tiles* |
| Lista con filtro y acciones | Empleados, Incidencias, Usuarios | Fiori: *list report* |
| Página de objeto por secciones | Formulario de empleado | Fiori: *object page* |
| Maestro-detalle | Nómina: periodos, recibos y desglose | Fiori: *flexible column layout* |
| Color de estado constante | Estados de periodo, incidencia y usuario | Fiori: *semantic colors* |
| Errores juntos | Alta de empleado y de empresa | Evita guardar diez veces para ver diez errores |

# 5. Registro de flujos alternos y de excepción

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
