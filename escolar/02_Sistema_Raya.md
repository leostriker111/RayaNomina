---
titulo: Raya 2.0 · sistema de nómina semanal
subtitulo: Qué hace, cómo calcula, cómo está construido y qué se dejó fuera
autor: Equipo Raya · 4NV40 Administración de Bases de Datos · UPIICSA-IPN
fecha: diciembre de 2026
---

# El sistema

## Qué es Raya

**Raya es el sistema de nómina semanal de Teocintle Panadería, una empresa ficticia de Puebla con 40 trabajadores.** Lleva la plantilla, recoge lo que pasó en la semana (faltas, incapacidades, horas extra), calcula cada recibo conforme a la ley de 2026, pide la autorización de Dirección, "timbra" los recibos y los entrega en PDF.

Se construyó con tres piezas:

| Pieza | Tecnología | Dónde |
|---|---|---|
| Base de datos | PostgreSQL 16+ · 11 tablas, triggers, vistas | carpeta `bd` |
| Aplicación de escritorio | Python 3.12 + CustomTkinter | carpeta `app` |
| Herramienta CASE | brModelo modificado (Java) + servidor MCP | carpeta `case` |

La versión 2.0 simplifica la 1.0 a petición del profesor: menos tablas y menos pantallas, con la lógica revisada a fondo. Lo que se dejó fuera está listado al final de este documento.

## Quién lo usa

**Cada paso de la semana lo da un rol distinto, para que nadie pueda solo capturar, calcular y pagar.**

| Rol | Qué ve | Qué hace |
|---|---|---|
| Supervisión | Inicio, Incidencias | Captura faltas, incapacidades y horas extra de su gente |
| Recursos Humanos | Inicio, Empleados, Incidencias, Consultas | Altas, cambios, bajas, descuentos y accesos; aprueba o rechaza incidencias |
| Nóminas | Inicio, Empleados, Nómina, Consultas | Abre la semana, calcula, paga y timbra |
| Dirección | Inicio, Empleados, Nómina, Consultas | Autoriza o rechaza la semana |
| Empleado | Mis recibos | Ve y descarga sus recibos ya pagados |

Cualquier usuario que además sea trabajador ve también *Mis recibos*.

## La semana paso a paso

1. **Nóminas abre la semana** (lunes a domingo; se paga el lunes siguiente).
2. **El supervisor captura** las incidencias: una por tipo y empleado. Si se equivoca, la vuelve a capturar y se corrige.
3. **RH revisa**: aprueba o rechaza (con motivo). Quien capturó no puede aprobar.
4. **Nóminas calcula.** Si queda alguna incidencia sin revisar, el sistema no deja calcular.
5. **Dirección revisa los totales** por área y autoriza o rechaza con un motivo (se regresa a "abierta").
6. **Nóminas paga y timbra**: cada recibo recibe su UUID, se generan los PDF, el archivo para cada banco y un correo por empleado.
7. **El empleado ve su recibo** en *Mis recibos*.

> La base impone este camino con un trigger: aunque alguien entre por pgAdmin, una semana no puede saltarse un paso ni cambiarse después de autorizada.

# El cálculo

## Cómo se calcula un recibo

**El cálculo vive en un solo archivo (`app/raya/calculo.py`) que no toca la base ni la pantalla.** Recibe números y regresa números, por eso se prueba con casos hechos a mano. Cada renglón del recibo guarda la cuenta que se hizo, con los números, para poder explicarla.

| Paso | Regla | Fundamento |
|---|---|---|
| Días pagados | 7 menos 7/6 por cada día no trabajado (falta, incapacidad o antes del ingreso) | Arts. 69 y 72 LFT |
| Sueldo | salario diario × días pagados | — |
| Horas extra | las primeras 9 de la semana dobles, las siguientes triples (todas se pagan) | Arts. 67 y 68 LFT |
| Exención horas extra | 50 % de las dobles hasta 5 UMA por semana; completas si gana el mínimo | Art. 93-I LISR |
| ISR | tarifa mensual × 7/30.4, menos el subsidio para el empleo | Art. 96 LISR, Anexo 8 RMF 2026 |
| Subsidio | 15.02 % de la UMA mensual si el ingreso del mes ≤ 11,492.66 | Decreto DOF 31-12-2025 |
| SBC | salario × (1 + (15 + vacaciones × 25 %) / 365), entre 1 salario mínimo y 25 UMA | Arts. 27 y 28 LSS |
| IMSS | 0.40 % excedente 3 UMA + 0.25 % + 0.375 % por días asegurados; 0.625 % + 1.125 % por días trabajados | LSS |
| Salario mínimo | no se le retiene ISR ni IMSS ni cuota sindical | Arts. 96 LISR, 36 LSS, 97 LFT |
| Cuota sindical | 1 % del sueldo a sindicalizados | Art. 110-VI LFT |
| Descuentos | INFONAVIT, FONACOT (tope 20 % del sueldo) y préstamo (tope 30 % del excedente del mínimo); nunca neto negativo | Art. 110 LFT |

Los valores de ley (salario mínimo 315.04, UMA 117.31, tarifa del ISR, cuotas) están en `app/raya/parametros_2026.py`, cada uno con su fuente. En enero se usa la UMA de 2025 porque la nueva entra en vigor el 1 de febrero.

## Cómo se revisó el cálculo

**Tres revisiones independientes antes de darlo por bueno.**

1. **Casos hechos a mano:** 18 pruebas automáticas con el resultado calculado con calculadora y la cuenta escrita en el comentario (`pruebas/test_calculo.py`).
2. **Revisión legal cruzada:** el código se mandó a tres modelos de IA con la instrucción de buscar errores contra la LFT, LSS y LISR. De sus observaciones se aceptaron 4 (incapacidad y séptimo día, IMSS por días enteros, cuota sindical al mínimo, tope de FONACOT) y se rechazaron 3 con fundamento (el subsidio ya no es tabla, la cuota fija del IMSS es patronal, el tope de horas extra es de 5 UMA por semana).
3. **Revisión de errores de programación:** otra ronda buscó fallas en el código y el SQL; se corrigieron 8 (por ejemplo, recapturar una incidencia sumaba la cantidad vieja al tope de 7 días).

Resultado: **32 pruebas automáticas, todas pasan**: 18 del cálculo y 14 contra la base (triggers, permisos, bloqueo de cuenta, bitácora, saldos y una semana completa de punta a punta).

# Cómo está construido

## Arquitectura en tres capas

**Base, lógica y pantallas, y cada capa solo habla con la de abajo.**

- **Base (`bd/`):** las tablas y las reglas que protegen dinero y evidencia legal (CHECK, triggers, permisos).
- **Lógica (`app/raya/`):** el cálculo, el camino de la semana, la seguridad. Todo el SQL está en `consultas.py`, cada consulta en una cadena de texto con nombre: para saber qué le pide la aplicación a la base basta buscar el nombre.
- **Pantallas (`app/pantallas/`):** solo muestran y llaman a la lógica; nunca escriben SQL.

Cada escritura va en una transacción: si algo falla a la mitad (el recibo 12 de 40), no se guarda nada. La aplicación entra como `raya_app`, un usuario con los permisos mínimos.

## Seguridad

**Lo esencial de un sistema que maneja sueldos y datos personales.**

- Contraseñas con hash **Argon2id**: ni quien lee la base puede saberlas.
- **Bloqueo** de 15 minutos tras 5 intentos fallidos; el mismo mensaje si el correo no existe, para no revelar qué correos hay.
- **Recuperación** con un código de 6 dígitos que vence en 15 minutos (también se guarda solo su hash).
- **Separación de funciones**: quien captura no aprueba; quien calcula no autoriza.
- **Bitácora** que la aplicación no puede modificar, sin copiar nunca un hash.
- Consultas con **parámetros**, nunca pegando texto: no hay inyección de SQL.

## La herramienta CASE: brModelo edición CASE

**El modelo se diseñó en brModelo, la herramienta de la materia, modificada para que hiciera lo que hacen Oracle Data Modeler, ERwin o PowerDesigner.** Se conservó su aspecto; las funciones nuevas están en los menús que ya tenía (*Diagrama → Comandos*).

| Función nueva | Qué hace |
|---|---|
| Interfaz en español | Todos los textos traducidos, mismo diseño |
| Convertir a lógico automáticamente | Conceptual → relacional sin preguntas, resolviendo conflictos (recursivas, 1:1, dos relaciones a la misma tabla, entidades asociativas) y anotando cada decisión |
| Generar código | Script SQL para 21 manejadores, la misma lista que SAP PowerDesigner (PostgreSQL, SQL Server, Azure SQL, Oracle, MySQL, MariaDB, SAP HANA, SAP ASE, SAP SQL Anywhere, IBM Db2 LUW y z/OS, Informix, Netezza, Teradata, Greenplum, Redshift, Hive, Access, Firebird, SQLite y ANSI); código Python; diccionario de datos |
| Convertir a modelo NoSQL | Modelo de documentos para MongoDB: qué se incrusta y qué se referencia, y por qué |
| Revisar el modelo | Errores (sin llave, tipos que no coinciden) y avisos (posibles datos repetidos, nombres) |
| Puerto de control + MCP | Un asistente de IA (Claude) puede abrir, convertir y generar código en brModelo |

También se corrigió un error de brModelo: dos relaciones entre las mismas entidades se fundían en una sola llave foránea.

![Los comandos nuevos dentro del menú que ya existía](capturas/13_brmodelo_menu_comandos.png)

## Instalación

**Un solo instalador trae Raya y brModelo CASE (con su propio Java).** Solo hace falta PostgreSQL 16 o más reciente.

Para reinstalar desde GitHub en cualquier computadora, borrando la versión anterior, basta un comando en PowerShell (con `gh` ya autenticado):

```
iex ((gh api -H "Accept: application/vnd.github.raw" "repos/leostriker111/RayaNomina/contents/herramientas/reinstalar.ps1?ref=v2.0.0") -join "`n")
```

Cierra los programas, desinstala lo anterior, borra las bases viejas, baja el instalador de la última versión, crea la base con la demostración y, si hay Claude Code, registra el MCP de brModelo.

# Consultas útiles

## Las consultas y cuándo usarlas

**Doce consultas listas en la pantalla *Consultas* y en `bd/07_consultas_utiles.sql`.** Solo leen; se muestran con su SQL para aprender de ellas.

| Consulta | Úsela cuando... |
|---|---|
| Plantilla activa por área | quiera saber cuánta gente hay en cada área y cuánto suman sus salarios (turnos, presupuesto) |
| Salarios fuera del tabulador | vaya a revisar aumentos: quién gana menos o más de lo que marca su puesto |
| Quién reporta a quién | necesite el organigrama (relación recursiva empleado-jefe) |
| Costo de cada semana | compare semanas o prepare el flujo de caja |
| Horas extra del año por empleado | sospeche falta de personal o abuso del límite legal |
| Faltas e incapacidades del año | arme un expediente o hable con quien falta seguido |
| Préstamos y créditos con saldo | finanzas pregunte qué se debe y cuánto se ha cobrado |
| ISR e IMSS retenidos por semana | prepare las declaraciones del mes ante el SAT y el IMSS |
| Cambios de salario (bitácora) | haya una auditoría o una aclaración: antes, después, quién y cuándo |
| Últimos movimientos (bitácora) | quiera saber qué pasó hoy en las tablas sensibles |
| Usuarios bloqueados o con intentos fallidos | revise la seguridad de las cuentas |
| Empleados sin acceso al sistema | vaya a dar usuario a quien no puede ver sus recibos |

# Alcance

## Lo que quedó fuera (y por qué)

**Para que el proyecto se pudiera revisar completo, la 2.0 deja fuera lo que la 1.0 hacía de más.** Todo sigue en la versión 1.0 (etiqueta `v1.0.0` del repositorio) si se quiere retomar.

| Se quitó | Por qué |
|---|---|
| Nómina quincenal | La panadería paga por semana |
| Aguinaldo y PTU (nóminas extraordinarias) | Cálculos de una vez al año con reglas propias (art. 174 RLISR) |
| Finiquito y liquidación | Cálculo aparte del ciclo semanal |
| Vacaciones, prima vacacional y prima dominical como incidencias | Agregan reglas de exención acumuladas en el año |
| Costo patronal (IMSS patronal, INFONAVIT 5 %, impuesto sobre nómina) | El recibo del trabajador no lo necesita |
| Prestaciones distintas por puesto o por persona | Todos reciben las de ley |
| Contratos con sus tipos y modalidades (prueba, capacitación) | El salario y la fecha de ingreso bastan para la nómina |
| Turnos y jornadas nocturna o mixta | Jornada diurna de 8 horas para todos |
| CFDI real con certificado (CSD) y cancelaciones | El timbre es simulado: un UUID |
| Envío real de correos | Los correos quedan en la carpeta `salidas/buzon` |
| Checador (importar el Excel del escáner QR) | Las faltas se capturan a mano |
| Pantalla de configuración de la empresa | Los datos de la empresa están en `config.py` |
| Supervisores limitados a sus áreas | El supervisor ve a toda la plantilla |
| Reingresos de un mismo trabajador | Un trabajador dado de baja no se reactiva |
