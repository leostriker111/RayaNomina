# Plan de trabajo · Raya, sistema de nómina para Teocintle Panadería

**Metodología: híbrida.** Requerimientos en cascada (se cierran con la entrevista) y
construcción en iteraciones cortas tipo Scrum. Razón: en nómina casi todo está escrito en
la ley (eso se puede definir de una vez), pero los valores cambian cada año (UMA, salario
mínimo, tablas de ISR, jornada de 40 h) y el cliente va a pedir ajustes al ver el sistema.

**Control de versiones:** Git con `main` (lo entregado), `develop` (lo integrado) y una rama
`fase/NN-nombre` por fase; cada fase termina en un *pull request* hacia `develop`
(descripción lista en `profesional/pull_requests/`). Versiones con SemVer
(`MAYOR.MENOR.PARCHE`) y mensajes de commit con *Conventional Commits* (`feat:`, `fix:`,
`docs:`…). Documentos: cada versión anterior se mueve a `Workbench/trashcan` con sufijo `_vN`.

## Fases

| Fase | Entregable | Estado |
|---|---|---|
| 0 | Investigación legal y técnica (leyes oficiales, tablas 2026, SAT) | ✅ |
| 1 | Entrevista de requerimientos | ✅ (cerrada el 21-oct con las respuestas del cliente) |
| 2 | Diagrama del proceso de nómina | ✅ |
| 3 | Especificación de requerimientos (SRS) + reglas de negocio | ✅ (versión 2.0) |
| 4 | Identidad de marca (Raya y Teocintle) | ✅ |
| 5 | UML: los 14 diagramas de UML 2.5 | ✅ |
| 6 | Modelo de datos: E-R → relacional → PostgreSQL (nómina + acceso) | ✅ (diagramas generados desde la base) |
| 7 | Motor de cálculo (ISR, subsidio, IMSS, INFONAVIT, prestaciones) con pruebas | ✅ (incluye aguinaldo y PTU) |
| 8 | CFDI 4.0 + nómina 1.2, sello CSD y PAC simulado | ✅ |
| 9 | Recibo PDF, correo y almacén de archivos | ✅ (correo real opcional) |
| 10 | Aplicación: CRUD de empleados e interfaz inspirada en SAP Fiori | ✅ (más configuración, checador QR y autoservicio) |
| 11 | Documentación escolar: proceso explicado, guías para principiantes, APA | ✅ |
| 12 | Registro de patrones y flujos alternos, revisión de código limpio | ✅ |
| 13 | Integración, versión 1.0.0, PR finales, subida a GitHub privado | ✅ 1.0.0 integrada e instalador; la subida a GitHub espera la confirmación del cliente |

## ▶ INICIO DEL LOOP DE CONSTRUCCIÓN (fases 7 a 12)

Cada vuelta del loop:

1. Tomar el siguiente requerimiento pendiente del SRS.
2. Escribir primero la prueba (el caso real con números a mano).
3. Escribir el código más simple y explícito que la pase.
4. **Refactorizar** para legibilidad (Clean Code: nombres que se leen, funciones cortas,
   sin "una sola línea mágica"; `if` y `for` explícitos aunque ocupen más renglones).
5. Actualizar diagrama, bitácora y matriz de trazabilidad.
6. Commit en la rama de la fase.

El loop termina cuando todos los requerimientos "Debe" del SRS están en verde.
