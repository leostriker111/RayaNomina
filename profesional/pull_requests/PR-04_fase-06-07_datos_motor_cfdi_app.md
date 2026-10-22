# PR #4 · fase/06-07-datos-y-calculo → develop · Base de datos, motor, CFDI, entrega y aplicación

## Qué trae
- Bases `nomina` y `nomina_acceso` (34 + 5 tablas), auditoría por disparadores, máquina de estados del periodo en la base, parámetros legales 2026, catálogos del SAT y 40 empleados de prueba con identificadores válidos.
- Motor de cálculo puro (ISR, subsidio, IMSS por ramo, INFONAVIT, prestaciones, prelación de descuentos).
- CFDI 4.0 con nómina 1.2: cadena original con las XSLT del SAT, sello RSA-SHA256, validación contra los XSD y PAC simulado.
- Dispersión bancaria, recibo PDF, correo al buzón de pruebas y aplicación CustomTkinter inspirada en SAP Fiori.

## Cómo revisarlo
1. `herramientas\reconstruir_demo.ps1` y luego `python -m pytest pruebas -q`.
2. Abrir con `correr.bat`, entrar como Nóminas y revisar el desglose de un recibo de la semana 42.

## Hallazgos corregidos en esta fase
- INFONAVIT en veces UMA usaba la UMA mensual.
- Un periodo cerrado podía reabrirse como superusuario: ahora lo impide un disparador.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
