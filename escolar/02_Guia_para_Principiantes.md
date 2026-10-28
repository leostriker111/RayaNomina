---
title: "Guía para principiantes: cómo se construyó Raya"
subtitle: "Del problema al sistema, paso a paso y con analogías"
author: "Claude Opus 5.5 (Anthropic) · para Leonardo Aguayo Lemus · 4NV40 Administración de Bases de Datos, UPIICSA-IPN"
date: "22 de octubre de 2026 · Documento escolar E-02"
toc: true
---

# 1. El mapa del proyecto

Construir un sistema es como construir una casa: primero se platica con el dueño (entrevista),
se escriben los planos (requerimientos y diagramas), se echan los cimientos (base de datos),
se levantan los muros (código) y al final se revisa todo antes de entregar las llaves
(pruebas e instalador).

| Etapa | En la casa | En Raya | Documento |
|---|---|---|---|
| 1 | Platicar con el dueño | Entrevista de 58 preguntas | RS-NOM-00 |
| 2 | Los planos | Requerimientos, reglas de negocio | RS-NOM-01 |
| 3 | El recorrido por la casa | Diagramas de proceso (P1–P3) | Carpeta `diagramas/proceso` |
| 4 | Los cimientos | Modelo de datos y base PostgreSQL | RS-NOM-03 |
| 5 | Los muros | Código en Python | RS-NOM-05 |
| 6 | La inspección | 73 pruebas automáticas | RS-NOM-08 |
| 7 | Entregar las llaves | Instalador y manual | RS-NOM-07 |

# 2. Conceptos de bases de datos, con analogías

| Concepto | Analogía | En Raya |
|---|---|---|
| Base de datos | Un archivero | `nomina` y `nomina_acceso` |
| Tabla | Un cajón del archivero, con fichas del mismo tipo | `empleado`, `recibo` |
| Renglón (registro) | Una ficha | Un empleado |
| Columna (atributo) | Un dato de la ficha | `rfc`, `salario_diario` |
| Llave primaria | El número de folio único de cada ficha | `id_empleado` |
| Llave foránea | Una ficha que dice "ver ficha 25 del otro cajón" | `recibo.id_empleado` |
| Restricción `CHECK` | Un guardia que revisa cada ficha antes de guardarla | Neto nunca negativo |
| Índice | El índice alfabético de un libro | Búsqueda por RFC |
| Transacción | Un cajero que entrega todo el cambio o nada | El alta del empleado |
| Disparador (trigger) | Una alarma que suena sola cuando alguien abre un cajón | La bitácora de auditoría |
| Vista | Una "fotocopia" armada de varios cajones, siempre al día | `v_costo_periodo` |

## 2.1 Del modelo E-R al relacional

1. **Modelo conceptual (E-R).** Se dibujan las *cosas* (entidades: empleado, contrato) y cómo
   se relacionan ("firma", "cobra"), sin pensar todavía en tablas. Raya usa la notación
   **pata de gallo**, en la que la línea entre dos entidades dice en cada punta cuántas
   participan: `||` uno, `|o` cero o uno, `<o` cero o muchos (Figuras R1 y R2).
2. **Modelo relacional.** Cada entidad se vuelve tabla; cada relación 1:N se vuelve una llave
   foránea en el lado "muchos"; cada relación N:M se vuelve una **tabla puente**.
3. **Modelo físico.** Se escribe en SQL para un gestor concreto (PostgreSQL), con tipos de
   dato, restricciones e índices.

**Ejemplo de N:M.** Un recibo tiene muchos conceptos (sueldo, ISR, IMSS) y un concepto aparece
en muchos recibos. No se puede guardar con una sola llave foránea: se crea `recibo_concepto`,
que además guarda el importe de ese concepto en ese recibo.

## 2.2 Cardinalidad: cuántos con cuántos

Se escribe como (mínimo, máximo). "Un empleado firma (1, N) contratos" significa: al menos uno
y pueden ser muchos (uno por cada recontratación); "un contrato es de (1, 1) empleado":
exactamente uno. El mínimo sale de si la llave foránea admite nulos o no.

# 3. Las decisiones de diseño, explicadas

## 3.1 ¿Por qué dos bases de datos?

**Analogía.** En un banco, las llaves de las cajas fuertes no se guardan en el mismo cajón que
los expedientes de los clientes. Si alguien logra abrir el cajón de expedientes, no encuentra
las llaves. Así, la base de usuarios y contraseñas va aparte de la de la nómina.

## 3.2 ¿Por qué los archivos (PDF, XML) no van dentro de la base?

**Analogía.** Una biblioteca no guarda los libros dentro del fichero: el fichero solo dice en
qué estante está cada libro. Si los libros estuvieran dentro del fichero, cada copia de
seguridad del fichero pesaría lo que toda la biblioteca. Raya guarda los archivos en carpetas
(el almacén) y en la base solo su ubicación, tamaño y una "huella" (SHA-256) que delata si
alguien los cambió.

## 3.3 Hash no es cifrado

| | Cifrar | Hash |
|---|---|---|
| Analogía | Guardar algo en una caja fuerte: con la llave se recupera | Pasar fruta por la licuadora: no se puede "deslicuar" |
| ¿Se puede recuperar el original? | Sí, con la llave | No |
| Uso en Raya | La llave del CSD (viene cifrada del SAT) | Contraseñas y códigos de recuperación |

Para comprobar una contraseña, Raya licúa lo que el usuario escribe y compara el resultado con
el licuado guardado. Por eso **nadie, ni el administrador, puede ver una contraseña**: solo
existe el licuado. Se usa Argon2id, que además es lento a propósito para que probar millones
de contraseñas sea impráctico.

## 3.4 ¿Por qué nada se borra?

Los recibos timbrados son evidencia fiscal por cinco años. Si se borrara a un empleado, sus
recibos quedarían huérfanos. Por eso se usa la **baja lógica**: el renglón se queda y solo
cambia su estado a "BAJA".

## 3.5 ¿Por qué las reglas también están en la base?

**Analogía.** La aplicación es la recepcionista que revisa los papeles; la base es la bóveda
con cerradura propia. Aunque alguien se brinque a la recepcionista (por ejemplo, con una
consulta escrita a mano), la bóveda no abre si no se cumple la regla. Ejemplo real: durante
las pruebas, un script de superusuario regresó un periodo cerrado a abierto; desde entonces
un disparador lo impide hasta al superusuario.

## 3.6 La máquina de estados del periodo

Un periodo pasa por estados en un orden fijo: ABIERTO → CALCULADO → EN AUTORIZACIÓN →
AUTORIZADO → PAGADO → TIMBRADO → CERRADO (con la vuelta RECHAZADO → CALCULADO). Es como el
semáforo de un trámite: no se puede pagar algo que no se autorizó.

# 4. El código, explicado

## 4.1 Capas

| Capa | Analogía | Archivos |
|---|---|---|
| Interfaz | El mostrador donde atiende el empleado | `ventanas/*.py` |
| Servicios | El gerente que revisa permisos y decide qué hacer | `raya/empleados.py`, `nomina.py`... |
| Motor de cálculo | La calculadora: solo hace cuentas | `raya/calculo.py` |
| Base de datos | El archivero con cerradura | PostgreSQL |

## 4.2 ¿Qué es una prueba automática?

Un programa que revisa a otro programa. Ejemplo: "si un panadero gana 450 diarios y trabaja 7
días, su sueldo debe ser 3,150". La cuenta se hace primero con calculadora, leyendo la ley; si
el programa no da lo mismo, la prueba falla. Así se encontró un error real en el descuento de
INFONAVIT.

## 4.3 Git en una página

| Concepto | Analogía |
|---|---|
| Repositorio | El cuaderno del proyecto con todas sus versiones |
| Commit | Una foto del cuaderno con una nota de qué cambió |
| Rama | Una copia del cuaderno para probar algo sin estropear el original |
| Pull request | Pedir que revisen la copia antes de pasarla al cuaderno principal |
| Etiqueta (tag) | Ponerle nombre a una foto importante: "versión 1.0.0" |

Raya usa `main` (lo entregado), `develop` (lo que se va integrando) y una rama por fase.

## 4.4 La metodología: híbrida

**Cascada** para los requerimientos (la ley no cambia de un día para otro: conviene fijarla de
una vez) y **Scrum** para construir (en vueltas cortas, mostrando avances y corrigiendo). Es
como planear un viaje: la ruta se decide antes de salir, pero en el camino se ajusta dónde
comer.

# 5. Cómo correr el proyecto

| Para | Comando |
|---|---|
| Crear las bases con la demostración | `herramientas\crear_todo.ps1` |
| Dejar la demostración como nueva (con dos periodos timbrados) | `herramientas\reconstruir_demo.ps1` |
| Abrir la aplicación | `correr.bat` |
| Correr las pruebas | `python -m pytest pruebas -q` |
| Regenerar los diagramas de datos | `python ..\..\..\Workbench\herramientas\diagramas_desde_bd.py diagramas\datos` |
| Compilar el instalador | `herramientas\empaquetar.ps1` |

Las contraseñas de prueba están en `CONTRASENAS_DE_PRUEBA.md`.

# 6. Glosario rápido

| Término | Significado |
|---|---|
| CFDI | Comprobante Fiscal Digital por Internet: el recibo electrónico oficial |
| CSD | Certificado de Sello Digital: la "firma" electrónica de la empresa |
| PAC | Proveedor que valida y timbra el CFDI |
| UUID | Folio fiscal único de cada CFDI |
| UMA | Unidad de Medida y Actualización (117.31 diarios en 2026) |
| SBC / SDI | Salario base de cotización / salario diario integrado (para el IMSS) |
| PTU | Participación de los trabajadores en las utilidades |
| RBAC | Control de acceso por roles: cada rol tiene permisos |
| Argon2id | Algoritmo de hash para contraseñas |
| SHA-256 | Algoritmo de huella digital de archivos |
