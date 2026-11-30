---
titulo: Guía para leer el código de Raya
subtitulo: Dónde está cada cosa, en qué archivo y en qué línea
autor: Claude Opus 5.5 (Anthropic) para Leonardo Aguayo Lemus
fecha: diciembre de 2026
---

# Cómo está armado

## El mapa en una página

**Raya son 3 capas que se leen de abajo hacia arriba:** la base de datos (carpeta `bd`), la lógica (carpeta `app/raya`, sin nada de pantallas) y las pantallas (carpeta `app/pantallas`). Una pantalla nunca escribe SQL: llama a una función de la lógica, y esa función usa una consulta con nombre de `consultas.py`.

| Para saber... | Abra | Busque |
|---|---|---|
| qué SQL manda la app | app/raya/consultas.py | el nombre en mayúsculas (Ctrl+F) |
| cómo se calcula un peso del recibo | app/raya/calculo.py | calcular_recibo, al final |
| qué pasa al presionar un botón | la pantalla (p_*.py) | el texto del botón |
| qué regla impone la base | bd/02_tablas.sql y bd/03_reglas.sql | CHECK o CREATE TRIGGER |
| un valor de ley (UMA, ISR) | app/raya/parametros_2026.py | el nombre del valor |

**Ejemplo de punta a punta (calcular la semana):** en `p_nomina.py` el botón «Calcular» llama a `nomina.calcular()`; esa función lee empleados con `EMPLEADOS_PARA_CALCULAR`, arma cada recibo con `calculo.calcular_recibo()` y lo guarda con `INSERTAR_RECIBO` e `INSERTAR_RENGLON`, todo dentro de una transacción. Si algo falla a la mitad, no se guarda nada.

# La aplicación (Python)

## app/raya_app.py

**Arranque: abre la ventana.** (21 líneas)


## app/raya/config.py

**A qué base se conecta y dónde guarda los PDF, el archivo del banco y los correos.** (51 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 37 | `_valor` | función |  |

## app/raya/bd.py

**Las tres funciones para hablar con PostgreSQL: consultar, consultar_uno y transaccion.** (58 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 21 | `conectar` | función |  |
| 25 | `consultar` | función |  |
| 30 | `consultar_uno` | función |  |
| 36 | `transaccion` | función | Abre una transacción. Al salir del "with" sin error se confirma (COMMIT); con error se |
| 50 | `mensaje_de_error` | función | El texto que ve el usuario cuando la base rechaza algo (un CHECK, un trigger, un UNIQUE). |

## app/raya/consultas.py

**TODO el SQL de la aplicación, cada consulta en una cadena con nombre.** (422 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 19 | `USUARIO_POR_CORREO` | SQL | SELECT usuario |
| 29 | `REGISTRAR_INTENTO_FALLIDO` | SQL | UPDATE usuario |
| 39 | `REGISTRAR_ENTRADA_CORRECTA` | SQL | UPDATE usuario |
| 44 | `GUARDAR_CODIGO_DE_RECUPERACION` | SQL | UPDATE usuario |
| 49 | `CAMBIAR_CONTRASENA` | SQL | UPDATE usuario |
| 56 | `INSERTAR_USUARIO` | SQL | INSERT usuario |
| 62 | `USUARIO_DE_EMPLEADO` | SQL | SELECT usuario |
| 70 | `LISTAR_AREAS` | SQL | SELECT area |
| 71 | `LISTAR_PUESTOS` | SQL | SELECT puesto |
| 72 | `PUESTO_POR_ID` | SQL | SELECT puesto |
| 79 | `LISTAR_EMPLEADOS` | SQL | SELECT v_empleado |
| 90 | `EMPLEADO_POR_ID` | SQL | SELECT empleado |
| 92 | `POSIBLES_JEFES` | SQL | SELECT empleado |
| 97 | `SIGUIENTE_NUMERO_DE_EMPLEADO` | SQL | SELECT empleado |
| 102 | `INSERTAR_EMPLEADO` | SQL | INSERT empleado |
| 111 | `ACTUALIZAR_EMPLEADO` | SQL | UPDATE empleado |
| 121 | `DAR_DE_BAJA` | SQL | UPDATE empleado |
| 127 | `CANCELAR_DESCUENTOS_DE_EMPLEADO` | SQL | UPDATE descuento |
| 133 | `DESCUENTOS_DE_EMPLEADO` | SQL | SELECT v_saldo_descuento |
| 140 | `INSERTAR_DESCUENTO` | SQL | INSERT descuento |
| 146 | `CANCELAR_DESCUENTO` | SQL | UPDATE descuento |
| 149 | `DESCUENTOS_ACTIVOS` | SQL | SELECT v_saldo_descuento |
| 156 | `APAGAR_DESCUENTOS_LIQUIDADOS` | SQL | UPDATE descuento |
| 165 | `INCIDENCIAS_DE_LA_SEMANA` | SQL | SELECT incidencia |
| 179 | `CAPTURAR_INCIDENCIA` | SQL | INSERT incidencia |
| 190 | `APROBAR_INCIDENCIA` | SQL | UPDATE incidencia |
| 195 | `RECHAZAR_INCIDENCIA` | SQL | UPDATE incidencia |
| 201 | `BORRAR_INCIDENCIA` | SQL | DELETE incidencia |
| 206 | `CONTAR_INCIDENCIAS_SIN_REVISAR` | SQL | SELECT incidencia |
| 211 | `INCIDENCIAS_APROBADAS_POR_EMPLEADO` | SQL | SELECT incidencia |
| 225 | `LISTAR_SEMANAS` | SQL | SELECT periodo |
| 233 | `SEMANA_POR_ID` | SQL | SELECT periodo |
| 234 | `ULTIMA_SEMANA` | SQL | SELECT periodo |
| 235 | `SEMANA_ABIERTA` | SQL | SELECT periodo |
| 237 | `ABRIR_SEMANA` | SQL | INSERT periodo |
| 244 | `EMPLEADOS_PARA_CALCULAR` | SQL | SELECT empleado |
| 251 | `BORRAR_RENGLONES_DE_LA_SEMANA` | SQL | DELETE desglose |
| 254 | `BORRAR_RECIBOS_DE_LA_SEMANA` | SQL | DELETE recibo |
| 256 | `INSERTAR_RECIBO` | SQL | INSERT recibo |
| 264 | `INSERTAR_RENGLON` | SQL | INSERT desglose |
| 269 | `MARCAR_CALCULADA` | SQL | UPDATE periodo |
| 270 | `REABRIR_SEMANA` | SQL | UPDATE periodo |
| 271 | `AUTORIZAR_SEMANA` | SQL | UPDATE periodo |
| 275 | `MARCAR_PAGADA` | SQL | UPDATE periodo |
| 277 | `TIMBRAR_RECIBO` | SQL | UPDATE recibo |
| 285 | `RECIBOS_DE_LA_SEMANA` | SQL | SELECT recibo |
| 296 | `RENGLONES_DEL_RECIBO` | SQL | SELECT v_recibo_detalle |
| 303 | `RECIBO_COMPLETO` | SQL | SELECT recibo |
| 316 | `MIS_RECIBOS` | SQL | SELECT recibo |
| 324 | `NOMINA_POR_AREA` | SQL | SELECT v_nomina_por_area |

## app/raya/parametros_2026.py

**Los valores de ley de 2026 (salario mínimo, UMA, tarifa del ISR, cuotas del IMSS).** (92 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 77 | `uma` | función | La UMA que estaba vigente en esa fecha (la de 2025 hasta el 31 de enero de 2026). |
| 82 | `dias_de_vacaciones` | función | Art. 76 LFT (reforma "vacaciones dignas", 2023): 12 días al cumplir 1 año, 2 más por año |

## app/raya/calculo.py

**El cálculo del recibo semanal. No toca la base: recibe números y regresa números.** (379 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 30 | `redondear` | función | A centavos, la mitad hacia arriba (2.345 -> 2.35), como lo hace el SAT. |
| 35 | `por_ciento` | función | por_ciento(1000, 10.88) -> 108.80. La ley escribe los porcentajes así. |
| 45 | `Trabajador` | clase | Lo que el cálculo necesita saber de un empleado. |
| 53 | `Semana` | clase | Las incidencias APROBADAS de la semana, ya sumadas. |
| 63 | `Descuento` | clase | Un descuento fijo activo. saldo = None si no tiene fin (INFONAVIT). |
| 72 | `Renglon` | clase | Un renglón del recibo (una fila de la tabla desglose). |
| 83 | `Recibo` | clase |  |
| 90 | `Recibo.total` | método |  |
| 94 | `Recibo.percepciones` | método |  |
| 98 | `Recibo.deducciones` | método |  |
| 102 | `Recibo.neto` | método |  |
| 110 | `dias_pagados` | función | Art. 69 y 72 LFT. Por 6 días de trabajo se pagan 7 (el séptimo es el descanso). Cada día |
| 130 | `horas_extra` | función | Art. 67 y 68 LFT: las primeras 9 horas extra de la semana se pagan al doble; las que |
| 170 | `isr_de_la_semana` | función | Art. 96 LISR. La tarifa es MENSUAL; para una semana se "encoge": cada límite y cada |
| 189 | `subsidio_de_la_semana` | función | Decreto del subsidio para el empleo (DOF 31-12-2025): 15.02 % de la UMA mensual, solo si |
| 202 | `isr` | función | ISR a retener = ISR de la tarifa - subsidio (el subsidio nunca lo vuelve negativo). |
| 221 | `anios_cumplidos` | función |  |
| 228 | `salario_base_de_cotizacion` | función | Art. 27 y 28 LSS. El salario "integrado" reparte en cada día lo que el trabajador |
| 252 | `imss` | función | Cuotas del trabajador sobre el SBC, por días ENTEROS de cotización (como el SUA del IMSS): |
| 285 | `cuota_sindical` | función | Art. 110-VI LFT: 1 % del sueldo, solo a quien es sindicalizado. Al salario mínimo no se le |
| 299 | `descuentos_fijos` | función | Se cobran en este orden: INFONAVIT, FONACOT, PRÉSTAMO. Cada uno: |
| 346 | `calcular_recibo` | función | Arma el recibo de una semana. Ver el orden al principio del archivo. |

## app/raya/nomina.py

**El camino de la semana: abrir, calcular, reabrir, autorizar, pagar.** (143 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 17 | `ErrorDeNomina` | clase | Algo impide el paso; el texto es el que ve el usuario. |
| 21 | `lunes_de` | función |  |
| 25 | `abrir_siguiente_semana` | función | Abre la semana que sigue a la última que existe (o la de hoy si no hay ninguna). |
| 43 | `dias_habiles_antes_de` | función | Lunes a sábado de la semana que pasaron antes de que la persona ingresara. |
| 48 | `calcular` | función | Calcula (o recalcula) todos los recibos de la semana. Regresa la lista de avisos. |
| 100 | `exigir_estado` | función | Revisa el estado ANTES de intentar el paso, para dar un mensaje claro (la base también lo impide). |
| 107 | `reabrir` | función | CALCULADO -> ABIERTO. Lo hace Nóminas para corregir algo, o Dirección al rechazar |
| 119 | `autorizar` | función | CALCULADO -> AUTORIZADO. Desde aquí los recibos ya no se pueden cambiar (trigger). |
| 126 | `pagar` | función | AUTORIZADO -> PAGADO, en una transacción: |

## app/raya/incidencias.py

**Capturar, aprobar, rechazar y borrar incidencias.** (48 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 16 | `capturar` | función |  |
| 27 | `aprobar` | función |  |
| 34 | `rechazar` | función |  |
| 44 | `borrar` | función |  |

## app/raya/empleados.py

**Revisar un formulario, dar de alta/cambiar/baja, descuentos, CLABE y NSS.** (116 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 21 | `banco_de` | función |  |
| 27 | `clabe_valida` | función | La CLABE trae un dígito de control (el 18.º). Se multiplica cada uno de los primeros 17 |
| 40 | `nss_valido` | función | El NSS trae un dígito verificador al final (algoritmo de Luhn sobre los 10 primeros). |
| 51 | `revisar` | función | Revisa un formulario de empleado. Regresa (problemas, avisos): los problemas impiden |
| 87 | `guardar` | función | Da de alta (si no trae id_empleado) o actualiza. Regresa el id_empleado. |
| 101 | `dar_de_baja` | función |  |
| 107 | `agregar_descuento` | función | monto_total vacío = sin fin (normal en INFONAVIT). Un préstamo siempre lo necesita. |
| 114 | `cancelar_descuento` | función |  |

## app/raya/seguridad.py

**Contraseñas (Argon2id), bloqueo, recuperación y qué ve cada rol.** (139 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 33 | `ErrorDeAcceso` | clase | No se pudo entrar; el texto es el que ve el usuario. |
| 38 | `Sesion` | clase |  |
| 45 | `Sesion.puede` | método |  |
| 52 | `hash_de` | función |  |
| 56 | `coincide` | función |  |
| 63 | `validar_contrasena` | función | Mínimo 10 caracteres con letras y números. Regresa el problema o None. |
| 72 | `entrar` | función | Regresa una Sesion o lanza ErrorDeAcceso. El mensaje es el MISMO si el correo no existe o |
| 96 | `pedir_codigo` | función | Genera un código de 6 dígitos, guarda SOLO su hash y "manda" el correo al buzón. |
| 114 | `cambiar_con_codigo` | función |  |
| 127 | `crear_acceso_de_empleado` | función | Le da a un empleado un usuario para ver sus recibos. Regresa la contraseña temporal |

## app/raya/documentos.py

**El PDF del recibo, el archivo del banco y los correos al buzón.** (184 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 28 | `pesos` | función |  |
| 32 | `dejar_correo_en_buzon` | función | Escribe el correo como archivo .eml (se abre con Outlook o Thunderbird). |
| 49 | `recibo_pdf` | función | Dibuja el recibo en una hoja carta. Regresa la ruta del PDF. |
| 147 | `archivo_banco` | función | Un archivo por banco con las transferencias de la semana (CLABE, nombre, importe) y uno de |
| 175 | `entregar_semana` | función | Después de pagar: PDF de cada recibo, archivos del banco y un correo por empleado. |

## app/pantallas/estilo.py

**Colores, letras, botones y tablas que comparten todas las pantallas.** (149 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 40 | `letra` | función |  |
| 44 | `preparar_tema` | función | Se llama una vez al arrancar: modo claro y estilo de las tablas (ttk.Treeview). |
| 59 | `boton_principal` | función |  |
| 64 | `boton_secundario` | función |  |
| 70 | `titulo` | función | Encabezado de pantalla: título y una línea que dice para qué sirve. |
| 79 | `tabla` | función | Una tabla. columnas = [(clave, encabezado, ancho, "izq"\|"der"), ...] |
| 100 | `llenar` | función | Borra la tabla y la llena. El id de cada renglón es el índice en 'filas'. |
| 111 | `formato` | función |  |
| 127 | `seleccionado` | función | La fila elegida en la tabla, o None. |
| 133 | `avisar` | función |  |
| 137 | `error` | función |  |
| 141 | `confirmar` | función |  |
| 145 | `pedir_texto` | función |  |

## app/pantallas/ventana.py

**Inicio de sesión, barra lateral y el cambio entre pantallas.** (161 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 31 | `Aplicacion` | clase |  |
| 47 | `Aplicacion.limpiar` | método |  |
| 51 | `Aplicacion.mostrar_inicio_de_sesion` | método |  |
| 75 | `Aplicacion.entrar` | método |  |
| 89 | `Aplicacion.recuperar` | método |  |
| 107 | `Aplicacion.salir` | método |  |
| 113 | `Aplicacion.mostrar_marco` | método |  |
| 146 | `Aplicacion.abrir` | método |  |
| 157 | `Aplicacion.ir_a` | método | Para que una pantalla mande a otra (ej. Inicio -> Incidencias). |

## app/pantallas/p_inicio.py

**Pantalla Inicio: en qué paso va la semana.** (84 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 23 | `PantallaInicio` | clase |  |

## app/pantallas/p_empleados.py

**Pantalla Empleados, su formulario y la ventana de descuentos.** (257 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 19 | `PantallaEmpleados` | clase |  |
| 52 | `PantallaEmpleados.cargar` | método |  |
| 57 | `PantallaEmpleados.elegido` | método |  |
| 63 | `PantallaEmpleados.editar` | método |  |
| 68 | `PantallaEmpleados.dar_de_baja` | método |  |
| 77 | `PantallaEmpleados.dar_acceso` | método |  |
| 93 | `PantallaEmpleados.descuentos` | método |  |
| 99 | `FormularioEmpleado` | clase | Alta (empleado = None) o cambio de un empleado. |
| 148 | `FormularioEmpleado.campo_de_texto` | método |  |
| 156 | `FormularioEmpleado.lista` | método |  |
| 166 | `FormularioEmpleado.guardar` | método |  |
| 201 | `VentanaDescuentos` | clase | Descuentos fijos de un empleado: INFONAVIT, FONACOT o préstamo. |
| 233 | `VentanaDescuentos.cargar` | método |  |
| 237 | `VentanaDescuentos.agregar` | método |  |
| 253 | `VentanaDescuentos.cancelar` | método |  |

## app/pantallas/p_incidencias.py

**Pantalla Incidencias.** (101 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 15 | `PantallaIncidencias` | clase |  |
| 54 | `PantallaIncidencias.cargar` | método |  |
| 60 | `PantallaIncidencias.capturar` | método |  |
| 73 | `PantallaIncidencias.elegida` | método |  |
| 79 | `PantallaIncidencias.aprobar` | método |  |
| 84 | `PantallaIncidencias.rechazar` | método |  |
| 91 | `PantallaIncidencias.borrar` | método |  |
| 96 | `PantallaIncidencias.ejecutar` | método |  |

## app/pantallas/p_nomina.py

**Pantalla Nómina semanal y la ventana del recibo.** (179 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 20 | `PantallaNomina` | clase |  |
| 43 | `PantallaNomina.cargar` | método |  |
| 52 | `PantallaNomina.mostrar_semana` | método |  |
| 96 | `PantallaNomina.hacer` | método |  |
| 109 | `PantallaNomina.abrir_semana` | método |  |
| 113 | `PantallaNomina.calcular` | método |  |
| 119 | `PantallaNomina.reabrir` | método |  |
| 123 | `PantallaNomina.autorizar` | método |  |
| 129 | `PantallaNomina.rechazar` | método |  |
| 134 | `PantallaNomina.pagar` | método |  |
| 139 | `PantallaNomina.ver_recibo` | método |  |
| 146 | `PantallaNomina.abrir_carpeta` | método |  |
| 152 | `VentanaRecibo` | clase | Los renglones de un recibo con la cuenta de cada uno. |
| 178 | `VentanaRecibo.pdf` | método |  |

## app/pantallas/p_recibos.py

**Pantalla Mis recibos (empleado).** (34 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 14 | `PantallaMisRecibos` | clase |  |
| 31 | `PantallaMisRecibos.abrir` | método |  |

## app/pantallas/p_consultas.py

**Pantalla Consultas (las consultas útiles).** (63 líneas)

| Línea | Nombre | Qué es | Para qué |
|---|---|---|---|
| 11 | `PantallaConsultas` | clase |  |
| 31 | `PantallaConsultas.actual` | método |  |
| 34 | `PantallaConsultas.mostrar` | método |  |
| 44 | `PantallaConsultas.ejecutar` | método |  |

# La base de datos (SQL)

## bd/01_crear_base.sql

**Crea la base raya y el usuario raya_app.**


## bd/02_tablas.sql

**Las 11 tablas con sus reglas CHECK, índices y el verbo de cada relación.**

| Línea | Nombre | Qué es |
|---|---|---|
| 24 | `area` | table |
| 30 | `puesto` | table |
| 39 | `concepto` | table |
| 51 | `empleado` | table |
| 79 | `usuario` | table |
| 101 | `periodo` | table |
| 123 | `incidencia` | table |
| 145 | `descuento` | table |
| 159 | `uq_un_descuento_activo` | index |
| 165 | `recibo` | table |
| 183 | `desglose` | table |
| 201 | `bitacora` | table |
| 217 | `ix_empleado_area` | index |
| 218 | `ix_empleado_puesto` | index |
| 219 | `ix_empleado_jefe` | index |
| 220 | `ix_incidencia_periodo` | index |
| 221 | `ix_descuento_empleado` | index |
| 222 | `ix_recibo_empleado` | index |
| 223 | `ix_desglose_concepto` | index |
| 224 | `ix_desglose_descuento` | index |
| 225 | `ix_bitacora_registro` | index |

## bd/03_reglas.sql

**Los triggers: bitácora, camino de la semana, recibos congelados, incidencias.**

| Línea | Nombre | Qué es |
|---|---|---|
| 24 | `registrar_en_bitacora` | function |
| 49 | `tg_bitacora_empleado` | trigger |
| 51 | `tg_bitacora_usuario` | trigger |
| 53 | `tg_bitacora_descuento` | trigger |
| 55 | `tg_bitacora_periodo` | trigger |
| 57 | `tg_bitacora_incidencia` | trigger |
| 70 | `validar_transicion_periodo` | function |
| 110 | `tg_periodo_transicion` | trigger |
| 118 | `proteger_recibo` | function |
| 141 | `tg_recibo_protegido` | trigger |
| 144 | `proteger_desglose` | function |
| 166 | `tg_desglose_protegido` | trigger |
| 172 | `validar_incidencia` | function |
| 200 | `tg_incidencia_valida` | trigger |

## bd/04_vistas_y_permisos.sql

**Las vistas y los permisos del usuario de la aplicación.**

| Línea | Nombre | Qué es |
|---|---|---|
| 12 | `v_empleado` | view |
| 27 | `v_saldo_descuento` | view |
| 39 | `v_recibo_detalle` | view |
| 48 | `v_nomina_por_area` | view |

## bd/05_catalogos.sql

**Los conceptos del recibo con su clave del SAT.**


## bd/06_datos_demo.sql

**La empresa de demostración (la genera herramientas/datos_demo.py).**

