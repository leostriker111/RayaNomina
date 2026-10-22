---
title: "Plan y resultados de pruebas"
subtitle: "Raya · Sistema de nómina · versión 1.0"
author: "Raya Software · Claude Opus 5.5 (Anthropic)"
date: "21 de octubre de 2026 · Documento RS-NOM-08 · versión 1.0"
toc: true
---

# 1. Estrategia

| Nivel | Qué se prueba | Cómo | Herramienta |
|---|---|---|---|
| Unitario | Motor de cálculo, validaciones, checador | Casos hechos **a mano**, con la cuenta escrita en el comentario de cada prueba | pytest |
| Integración | Servicios contra la base real: ciclo de nómina, permisos, configuración, acceso | Base de demostración; cada prueba crea y borra sus propios datos | pytest + PostgreSQL |
| Conformidad fiscal | CFDI 4.0 con nómina 1.2 | Validación contra los XSD oficiales del SAT; sello verificado | lxml + cryptography |
| Interfaz | Que cada pantalla se vea y funcione | Capturas automatizadas de la aplicación real, revisadas a ojo | `capturar_pantallas.py` |
| Instalación | Instalador, ejecutable, conexión y archivos de arranque | Instalación silenciosa y `Raya.exe --diagnostico` | Inno Setup |
| Demostración | El ciclo completo de dos periodos | `demo_ciclo_completo.py`: calcula, autoriza, dispersa, timbra 40 CFDI y cierra | Script |

**Principio.** Las pruebas del motor no se escriben copiando lo que el programa calcula, sino
calculando primero con calculadora a partir de la ley; el programa debe coincidir. Así se
encontró un error real: el descuento de INFONAVIT en "veces UMA" usaba la UMA mensual en lugar
de la diaria (bitácora del proyecto).

# 2. Cómo correrlas

```
python -m pytest pruebas -q
```

Las de integración necesitan la base de demostración (`herramientas\crear_todo.ps1`); si
PostgreSQL no está disponible, se marcan como omitidas en lugar de fallar.

# 3. Resultados

**Última corrida: 73 pruebas, 73 aprobadas, 0 fallidas** (22 de octubre de 2026).

| Archivo | Pruebas | Qué cubre |
|---|---|---|
| `test_calculo.py` | 25 | Vacaciones (art. 76), factor de integración, SBC con piso y tope, ISR mensual y proporcionado, subsidio, horas extra dobles/triples y su exención, cesantía por rango, cuotas IMSS, recibo completo, faltas y premios, salario mínimo sin ISR ni IMSS, neto nunca negativo, INFONAVIT en veces UMA, cuota sindical, aguinaldo completo y proporcional, reparto de PTU y su tope, redondeo |
| `test_validaciones.py` | 5 | Dígito verificador de RFC (con el RFC de pruebas del SAT), CURP, NSS y CLABE |
| `test_checador.py` | 7 | Código del gafete, turno nocturno, lectura doble, jornada sin salida, formato de reloj, lectura de Excel, propuestas de incidencias |
| `test_cfdi.py` | 4 | Cadena original, sello y timbre válidos contra XSD, XML alterado detectado, contraseña del CSD |
| `test_acceso.py` | 5 | Mensaje que no revela correos, bloqueo tras cinco fallos, recuperación con código, código guardado como hash |
| `test_configuracion.py` | 10 | Validación de empresa, una sola empresa, permisos, tabulador y jornada legales, CSD, contraseña temporal, usuarios |
| `test_permisos.py` | 5 | El empleado solo ve lo suyo, costos solo para quien corresponde, separación de funciones |
| `test_ciclo_nomina.py` | 8 | Ciclo semanal completo, rechazo y recálculo, abrir la siguiente semana, aguinaldo de punta a punta (40 CFDI tipo E validados), PTU con exclusiones, quincena, periodo cerrado inmodificable, horas triples |
| `test_datos_en_bd.py` | 4 | Identificadores de prueba válidos, auditoría de altas, bitácora intocable, prestaciones no bajan de la ley |

# 4. Pruebas de demostración y conformidad

| Prueba | Resultado |
|---|---|
| Ciclo completo semana 42 (35 trabajadores) | Calculado, autorizado, dispersado en 6 bancos y efectivo, 35 CFDI timbrados, cerrado |
| Ciclo completo quincena 19 (5 trabajadores) | 5 CFDI timbrados, cerrado |
| Validación de los 40 XML contra cfdv40, nomina12 y TimbreFiscalDigitalv11 | Sin errores |
| XML con el total alterado después de sellar | Rechazado por el PAC simulado (PAC301) |
| Instalación silenciosa y diagnóstico | Conecta a las dos bases, encuentra esquemas del SAT, certificado del PAC y almacén escribible |
| Capturas de las 18 pantallas | Revisadas; se corrigieron botones ocultos, columnas cortadas y textos alineados |

# 5. Matriz de requerimientos "Debe" y su verificación

| Requerimiento | Estado | Verificación |
|---|---|---|
| RF-EMP-01..04 | Cumplido | `test_configuracion`, capturas 11 y 12 |
| RF-EMP-05 | Cumplido | Tablas de parámetros 2026 (inspección) |
| RF-USR-01..07 | Cumplido | `test_acceso`, `test_configuracion`, `test_permisos` |
| RF-EMPL-01..06 | Cumplido | `test_validaciones`, `test_datos_en_bd`, capturas 03, 04 y 14 |
| RF-PAG-01..03 | Cumplido | `_guardar_cuenta`, restricción CLABE-banco, captura 14 |
| RF-PRE-01..04 | Cumplido | `test_datos_en_bd`, `test_calculo` (cuota sindical) |
| RF-INC-01, 03, 04, 06 | Cumplido | `test_checador`, `test_ciclo_nomina`, captura 15 |
| RF-INC-05 | Cumplido (aviso en el cálculo) | `test_horas_de_mas_se_avisan` |
| RF-CAL-01, 03..09, 12 | Cumplido | `test_calculo`, `test_ciclo_nomina` |
| RF-CAL-02 (aguinaldo y PTU en su periodo) | Cumplido | `test_aguinaldo_de_punta_a_punta`, `test_ptu_excluye_a_la_direccion_y_reparte_el_monto` |
| RF-AUT-01..03 | Cumplido | `test_ciclo_nomina`, demostración |
| RF-CFD-01..05 | Cumplido | `test_cfdi`, demostración |
| RF-REC-01..03, 05 | Cumplido | Demostración, `test_acceso` (correo) |
| RF-REP-01 | Cumplido | Captura 08 |
| RNF-01..12 | Cumplido | Ver RS-NOM-05, sección 6, e instalación |
