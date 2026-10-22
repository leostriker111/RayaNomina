---
title: "Proceso de nómina"
subtitle: "Raya · cómo trabaja la empresa, antes de hablar de sistemas"
author: "Raya Software · Análisis: Claude Opus 5.5 (Anthropic)"
date: "22 de octubre de 2026 · Documento RS-NOM-02A · versión 1.0"
toc: true
---

# 1. Propósito

Antes de modelar datos o escribir código, se documentó **cómo ocurre la nómina en la
empresa**: quién hace qué, en qué orden y con qué documentos. Los tres diagramas de proceso
(familia P) son la referencia para los casos de uso, el modelo de datos y las pantallas.

# 2. Mapa general

La Figura P1 muestra el proceso de punta a punta en nueve pasos: configurar la empresa,
contratar, registrar asistencia e incidencias, calcular, revisar y autorizar, pagar, timbrar,
entregar el recibo y cerrar el periodo con los reportes de costo y de pagos a IMSS, SAT y
estado. Los dos primeros ocurren una vez; del tercero al noveno se repiten cada periodo.

![Figura P1 · Mapa general del proceso de nómina](../diagramas/proceso/P1_mapa_general.png)

# 3. Configuración inicial

Una sola vez por instalación, de lo general a lo particular: la empresa y su certificado,
los usuarios, los catálogos y finalmente el personal, cuya forma de pago se toma del formato
que el trabajador firma al contratarse (Figura P2).

![Figura P2 · Configuración inicial](../diagramas/proceso/P2_configuracion_inicial.png)

| Paso | Responsable | Documento o evidencia |
|---|---|---|
| Registrar la empresa | Proveedor | Constancia de situación fiscal, tarjeta de registro patronal |
| Cargar el CSD | Proveedor | Archivos .cer y .key del SAT |
| Crear usuarios | Proveedor, Dirección | Contraseña temporal entregada en persona |
| Catálogos y política de prestaciones | Recursos Humanos | Organigrama y tabuladores |
| Alta de cada trabajador | Recursos Humanos | Expediente y formato FP-01 de forma de pago |
| Gafete con código QR | Supervisor | Gafete impreso desde Raya |

# 4. Ciclo de cada periodo

Cada semana (producción, reparto y sucursales) y cada quincena (administración) se repite el
ciclo de la Figura P3, con separación de funciones: quien captura no aprueba, quien calcula no
autoriza y quien autoriza no timbra.

![Figura P3 · Ciclo del periodo](../diagramas/proceso/P3_ciclo_del_periodo.png)

| Día (semana) | Actividad | Responsable |
|---|---|---|
| Lunes a domingo | Lecturas del escáner QR y captura de incidencias | Supervisor |
| Jueves | Aprobación de incidencias | Recursos Humanos |
| Viernes en la mañana | Cálculo de la prenómina y revisión | Nóminas |
| Viernes al mediodía | Autorización | Dirección |
| Viernes en la tarde | Dispersión al banco y timbrado | Nóminas |
| Sábado | Pago y entrega del recibo por correo | Banco y sistema |
| Lunes siguiente | Cierre del periodo | Nóminas |

# 5. Procesos extraordinarios

| Proceso | Cuándo | Base legal |
|---|---|---|
| Aguinaldo | Antes del 20 de diciembre | Art. 87 LFT |
| Participación de utilidades (PTU) | A más tardar en mayo del año siguiente al ejercicio | Arts. 117–131 LFT |
| Actualización de parámetros | Cada enero (salario mínimo) y cada febrero (UMA) | DOF, INEGI, CONASAMI |
| Renovación del CSD | Cada cuatro años | SAT |
