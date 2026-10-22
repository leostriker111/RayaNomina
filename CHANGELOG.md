# Historial de versiones

Formato basado en *Keep a Changelog*; versiones con SemVer (MAYOR.MENOR.PARCHE).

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
