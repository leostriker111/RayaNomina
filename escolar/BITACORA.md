# Bitácora del proyecto

Registro cronológico de decisiones, hallazgos y problemas. Lo más reciente va arriba.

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
