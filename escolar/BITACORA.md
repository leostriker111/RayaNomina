# Bitácora del proyecto

Registro cronológico de decisiones, hallazgos y problemas. Los días más recientes van arriba;
dentro de cada día, en orden de hora. Las horas coinciden con las del historial de git.

## 2026-10-28

**Explicación y guion de exposición (E-03).** Se volvieron a correr las pruebas con la base
encendida: 73 de 73. Se escribió el E-03, que explica el sistema en prosa, una sección por
página, y cierra con el guion de 18 minutos (Figura X01). Para la paginación, `md_word.py`
aprendió la opción `seccion-por-pagina`.

**Un solo diagrama E-R en lugar de veinte.** Revisión del cliente: los diagramas por área
(R1–R9 relacionales y C1–C8 de Chen, más el panorama R0) obligaban a armar el modelo en la
cabeza. Ahora es **una sola imagen** con las 40 tablas de las dos bases en pata de gallo, en
versión completa (R1, todas las columnas) y simplificada (R2, solo las llaves). Hallazgos al
medir los acomodos:
* agrupar las tablas en recuadros por área enredaba el dibujo (90 cruces), porque Graphviz
  apila los grupos; sin recuadros y con el área como color del encabezado, el dibujo queda
  ordenado de padres a hijas;
* las nueve líneas hacia `archivo` duplicaban los cruces, así que ahora `archivo` se dibuja
  completo una vez y aparece como atajo junto a cada tabla que lo usa;
* las referencias entre bases no son llaves foráneas: ya no llevan línea, y la columna dice a
  qué tabla de la otra base apunta.

Resultado: 10 cruces y ninguna línea encima de una tabla. Con 40 tablas y 55 líneas, un
dibujo sin ningún cruce no apareció en ninguno de los acomodos probados. Los diagramas por
área pasaron a `Workbench/trashcan/nomina_diagramas_por_area_v1`.

## 2026-10-22

**01:13 · Nóminas extraordinarias y apertura de periodos.** Al redactar el plan de pruebas
salió a la luz que el aguinaldo (requerimiento "Debe") y la apertura de periodos no tenían
código: los periodos solo existían porque los cargaban los datos de prueba. Se agregó
`abrir_periodo` y la nómina extraordinaria (aguinaldo y PTU) con CFDI de tipo E y periodicidad
99. La PTU reparte mitad por días y mitad por salarios, con tope de tres meses y sin directivos
(art. 127). Una prueba que escribí mal (esperaba aguinaldo proporcional exento) la corrigió el
código: 4,487.67 rebasa los 30 UMA. **Lección:** también las pruebas se revisan.

**Documentación.** Modelo de datos (RS-NOM-03), casos de uso con flujos alternos (RS-NOM-04),
arquitectura (RS-NOM-05), patrones y flujos alternos (RS-NOM-06), manual (RS-NOM-07), pruebas
(RS-NOM-08), diccionario de datos generado desde la base (A1) y los documentos escolares E-01 y
E-02.

## 2026-10-21 (tarde y noche)

**20:35 · UML completo.** Los casos de uso de PlantUML salían con líneas cruzadas en cualquier
dirección; se escribió un generador propio con acomodo fijo y una **revisión automática de
cruces**. Se completaron los 14 tipos de diagrama de UML 2.5, el mapa de navegación y los
bocetos de pantallas; cada uno se revisó viendo la imagen.

**Diagramas E-R generados desde la base.** Graphviz no garantiza dibujos sin cruces. El
generador ahora **mide** los cruces sobre la salida real y prueba acomodos hasta encontrar uno
limpio. Personal no salía limpio porque la tabla `archivo` la usan casi todas las áreas: se
trató como tabla transversal y se dibuja solo en su diagrama. El panorama se resolvió con
posiciones fijas de un dibujo plano diseñado a mano.

**Respuestas de la entrevista (cliente).** Seis cambios: sindicato (cuota sindical), checador
con escáner QR que llena un Excel, forma de pago capturada al contratar (sin correo), correo
real opcional marcado como real o de prueba, recuperación de contraseña con código, y estilo
ejecutivo con documento maestro. Con esto se cerró la toma de requerimientos.

**21:10 · Configuración inicial.** La aplicación ya arranca vacía de verdad: el Proveedor
registra empresa, CSD, catálogos y usuarios desde la pantalla de Configuración.

**21:21 · Ejecutable e instalador.** PyInstaller no debe compilar dentro de la carpeta
sincronizada (bloqueos de archivos): se compila en `%LOCALAPPDATA%\RayaTaller`. Se agregó
`Raya.exe --diagnostico` para confirmar, en la máquina instalada, que se conecta a la base y
encuentra sus archivos. El instalador se probó en modo silencioso y se desinstaló después.

**21:29 · Hallazgo de seguridad.** La pantalla de inicio mostraba el costo total de la nómina
a cualquier rol, incluidos empleados y supervisores. Se corrigió en la pantalla y en el
servicio (defensa en profundidad), con pruebas que lo verifican.

## 2026-10-21 (madrugada)

**01:08–01:41 · Base, motor, CFDI y aplicación.** Hallazgos registrados durante la
construcción:

- El descuento de INFONAVIT en "veces UMA" usaba la UMA mensual en lugar de la diaria; lo
  detectó la revisión a mano de un recibo semanal con un neto anormalmente bajo (749 pesos,
  empleado T0023).
- Una prueba, entrando como superusuario, regresó un periodo CERRADO a ABIERTO; se descubrió en
  la bitácora de auditoría y se agregó un disparador con la máquina de estados.
- El XSD de nómina limita la clave interna a 15 caracteres: se abreviaron las claves largas.
- Las hojas XSLT del SAT incluyen otras hojas que no se pueden descargar; se armó una hoja
  local con solo las necesarias.

## 2026-10-21

**00:00 · Arranque.** Leonardo pide el sistema de nómina para 4NV40. Se decide trabajar con
marcas ficticias (Raya = el software, Teocintle Panadería = la empresa cliente).

**00:30 · Investigación legal en fuentes primarias.** Se bajaron de la Cámara de Diputados
la LFT (última reforma DOF 14-05-2026), LSS (DOF 15-01-2026), LISR (DOF 01-04-2024), CFF y
LFPDPPP. Hallazgos que cambian el diseño:

- **Reforma de 40 horas (DOF 01-05-2026).** Jornada máxima: 48 h en 2026, 46 en 2027, 44 en
  2028, 42 en 2029 y 40 en 2030. Horas extra dobles: 9 h/semana en 2026, subiendo hasta 12 en
  2030; las que excedan (máx. 4) se pagan triples. → Los límites del motor de cálculo van
  **por año** en una tabla de parámetros, no en el código.
- **Registro electrónico de jornada obligatorio desde 2027** (art. 132-XXXIV). → El
  "checador" deja de ser opcional: es requerimiento legal.
- **Cesantía y vejez (patrón) sube cada año hasta 2030.** La tabla gradual del decreto del
  16-12-2020 viene como **imagen** en el PDF de la LSS (pág. 153); se leyó de ahí. 2026:
  3.150 % a 7.513 % según el rango de salario.
- **Enfermedad y maternidad:** el art. 106 todavía dice 13.9 % / 6 % / 2 %; los valores
  vigentes (20.40 %, 1.10 %, 0.40 %) salen de aplicar el transitorio DECIMONOVENO (diez
  años de ajustes de 0.65, 0.49 y 0.16 puntos). Se documenta el cálculo.
- **Exenciones del ISR (art. 93):** la ley dice "salario mínimo"; por la desindexación de
  2016 se aplican en UMA. Se deja como parámetro.

**00:35 · Valores 2026.** UMA 117.31 (desde 1-feb), salario mínimo 315.04 / 440.87 frontera,
tarifa ISR mensual del Anexo 8 RMF 2026 (se verificó que cada cuota fija cuadra con el
renglón anterior), subsidio para el empleo 15.02 % de la UMA mensual (535.65) hasta
11,492.66 de ingreso.

**00:40 · Archivos técnicos del SAT.** XSD de CFDI 4.0, nómina 1.2 y TFD 1.1; XSLT de la
cadena original (el SAT responde 403 a descargas automáticas: se usó el espejo de phpcfdi,
que es copia fiel); catálogo de nómina en Excel → CSV.

**00:42 · Repositorios de referencia.** `SAT-CFDI/python-satcfdi` (165 ★, mantenido) es la
mejor referencia en Python para CFDI; no hay proyectos abiertos de cálculo de nómina
mexicana con pruebas. El motor de cálculo se escribe desde cero, con pruebas.

**00:50 · Entrevista lista** (59 preguntas con propuesta por defecto). Mientras no haya
respuestas, se avanza con las propuestas.
