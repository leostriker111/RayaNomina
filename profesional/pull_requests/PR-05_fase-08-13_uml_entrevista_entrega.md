# PR #5 · fase/08-uml → develop · UML, respuestas del cliente, instalador y documentación final

## Qué trae
**Modelado**
- Los 14 tipos de diagrama de UML 2.5 (U01–U14), mapa de navegación y bocetos de pantallas.
- Diagramas E-R (Chen) y relacionales generados desde la base, sin cruces (medido), y diccionario de datos generado.

**Cambios pedidos por el cliente en la entrevista**
- Sindicato: cuota sindical solo a contratos sindicalizados (art. 110-VI LFT).
- Checador con escáner QR y Excel; gafetes con QR; propuestas de incidencias.
- Forma de pago capturada en el alta con la evidencia del formato FP-01 (sin correo).
- Correo real opcional (SMTP en `raya.ini`), marcado como real o de prueba.
- Recuperación de contraseña con código de un solo uso.

**Funcionalidad que completó los requerimientos "Debe"**
- Configuración inicial: la aplicación arranca vacía; empresa, CSD, catálogos y usuarios desde la interfaz.
- Apertura de periodos y nóminas extraordinarias de aguinaldo y PTU (CFDI tipo E).
- Mis recibos para el empleado; el inicio ya no muestra costos a quien no debe verlos.

**Entrega**
- Ícono, ejecutable (PyInstaller) e instalador por usuario (Inno Setup) con `Raya.exe --diagnostico`.
- Documentos RS-NOM-00 a 09, anexo A1, documento maestro, documentos escolares E-01 y E-02 y bitácora.

## Cómo revisarlo
1. `python -m pytest pruebas -q` (73 pruebas).
2. Instalar `instalador\Raya-1.0.0-instalador.exe` y correr `Raya.exe --diagnostico`.
3. Leer `profesional\RS-NOM_Documento_Maestro.pdf`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
