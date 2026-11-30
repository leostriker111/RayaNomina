# Historial de versiones

Formato basado en *Keep a Changelog*; versiones con SemVer (MAYOR.MENOR.PARCHE).

## [2.0.0] · 2026-11-30

Versión simplificada, para que el proyecto se pueda revisar completo.

### Cambiado
- Una sola base, `raya`, de 11 tablas (la 1.0 tenía dos: `nomina` y `nomina_acceso`).
- Nómina semanal únicamente; jornada diurna y prestaciones de ley para todos.
- Aplicación reescrita en Python sencillo: lógica en `app/raya`, pantallas en `app/pantallas`, todo el SQL como cadenas de texto con nombre en `consultas.py`.
- Cálculo revisado tres veces (casos a mano, revisión legal cruzada, revisión de errores); 32 pruebas automáticas.

### Agregado
- brModelo edición CASE: conversión automática E-R → relacional con resolución de conflictos, script SQL para los 21 manejadores de SAP PowerDesigner, transición a MongoDB, clases de Python, diccionario de datos, puerto de control y servidor MCP.
- `case/regenerar.ps1` rehace todo lo generado desde el modelo conceptual.
- Instalador con Raya y brModelo CASE (con su propio Java) y `herramientas/reinstalar.ps1` para reinstalar desde GitHub con un comando.
- Documentos de entrega en `escolar/`: modelo de datos, sistema (Word y PDF), guía de uso, diagramas vectoriales, presentación y guía para leer el código.

### Quitado (sigue en la 1.0)
- Nómina quincenal, aguinaldo y PTU, finiquito y liquidación.
- Vacaciones y primas como incidencias, costo patronal, contratos y turnos.
- CFDI real con certificado, envío real de correos, checador por QR y pantalla de configuración.

## [1.0.0] · 2026-10-22

Primera entrega a Molinos y Hornos Teocintle, S.A. de C.V.

### Funcionalidad
- Configuración inicial desde la aplicación: empresa, certificado de sello digital, áreas, puestos, turnos y usuarios con contraseña temporal.
- Personal: alta, consulta, cambio y baja lógica; contrato con tipo y modalidad de la LFT; historial salarial; forma de pago con evidencia del consentimiento.
- Asistencia: importación del Excel del escáner QR o del reloj checador, propuesta de incidencias, gafetes con QR y exportación del registro de jornada.
- Incidencias: captura por el supervisor de su área y aprobación por Recursos Humanos.
- Cálculo: sueldo, horas extra dobles y triples (reforma de 40 horas), primas, premios, previsión social, ISR con subsidio, IMSS por ramo, INFONAVIT, FONACOT, pensión alimenticia, cuota sindical y préstamos con prelación; neto nunca negativo.
- Nóminas extraordinarias de aguinaldo y PTU.
- Autorización de Dirección, dispersión bancaria, CFDI 4.0 con nómina 1.2 timbrado por un PAC simulado, recibo PDF y correo (de prueba o real).
- Mis recibos para el empleado; reportes de costo por centro de costo con exportación a Excel.
- Seguridad: contraseñas con Argon2id, bloqueo por intentos, recuperación con código, permisos por rol en pantalla, servicio y base de datos, bitácora de auditoría.

### Distribución
- Ejecutable para Windows con ícono propio e instalador sin permisos de administrador; creación opcional de las bases (demostración o vacía); diagnóstico de instalación.

### Pendiente para 1.1.0
- Finiquito y liquidación (RF-CAL-11), comparación contra el periodo anterior (RF-CAL-10).
- Importar empleados desde Excel y adjuntar expediente (RF-EMPL-08, 09).
- Cancelación de CFDI (RF-CFD-06; el esquema ya la soporta).
- Acumulados anuales y reporte de impuestos por enterar (RF-REP-02, 03).
