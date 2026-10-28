---
title: "Raya explicado: cómo funciona y cómo exponerlo"
subtitle: "El sistema de nómina contado en prosa, con analogías, y el guion para presentarlo"
author: "Claude Opus 5.5 (Anthropic) · para Leonardo Aguayo Lemus · 4NV40 Administración de Bases de Datos, UPIICSA-IPN"
date: "28 de octubre de 2026 · Documento escolar E-03"
toc: true
seccion-por-pagina: true
---

# 1. Estado del proyecto

**La respuesta corta.** Raya está terminado en su versión 1.0.0, entregada el 22 de octubre
de 2026. Desde ese día no ha cambiado nada: el código, la base de datos y los documentos son
los mismos que quedaron en la rama `main` con la etiqueta `v1.0.0`. Una etiqueta, en Git (el
programa que guarda el historial de versiones del proyecto), es como ponerle nombre a una foto
importante del álbum para encontrarla después sin buscar entre cientos.

**Qué ya existe.** Hay una aplicación de escritorio para Windows con su instalador
(`instalador\Raya-1.0.0-instalador.exe`, de unos 31 MB), dos bases de datos en PostgreSQL con
una empresa de demostración de 40 trabajadores y dos nóminas ya pagadas y timbradas, 73 pruebas
automáticas (se volvieron a correr el 28 de octubre: 73 de 73 aprobadas), más de cuarenta diagramas y diecisiete documentos, cada uno en Markdown
(el texto que se edita), en Word y en PDF (*Portable Document Format*, el formato que se ve
igual en cualquier computadora o teléfono).

**Si ya había PDF.** Sí y no. Había PDF de cada documento formal del proyecto, de un documento
maestro de 142 páginas que los reúne y de dos guías escolares. Lo que no había era un documento
que explicara el funcionamiento completo en prosa, con las abreviaturas desenredadas, las
preguntas de qué, cómo, por qué y qué pasaría si no, y un guion para exponerlo. Este documento
es ese faltante.

**Qué queda pendiente.** Dos cosas de distinta naturaleza. La primera es funcional y ya estaba
anotada para la versión 1.1.0: el finiquito y la liquidación (lo que se le paga a alguien al
terminar su relación de trabajo), la cancelación de comprobantes fiscales, importar empleados
desde Excel, adjuntar el expediente y los reportes de acumulados anuales. La segunda es
administrativa: subir el repositorio a GitHub como privado, que se dejó a propósito para el
final y espera tu confirmación.

**Una advertencia práctica.** PostgreSQL no arranca solo al encender la mini PC. Antes de
cualquier demostración hay que encenderlo; la sección 16 trae la lista de preparación
completa.

# 2. Los documentos que ya existen

**Por qué conviene conocerlos.** En una exposición, cada afirmación gana peso si puedes decir
"está en el documento tal". Esta página es el mapa del archivero: qué cajón abrir para cada
pregunta. Los documentos se dividen en dos familias, igual que en una obra de construcción hay
planos para el ingeniero y folletos para el comprador.

**La familia profesional** vive en `profesional/` y está escrita como si el proyecto se le
entregara a un cliente real. Lleva la clave RS-NOM (Raya Software, nómina) y un número. El
**RS-NOM-00** es la entrevista de 58 preguntas con tus respuestas como Director General. El
**RS-NOM-01** es el SRS (*Software Requirements Specification*, especificación de
requerimientos de software), escrito según la norma ISO/IEC/IEEE 29148, que es el formato
internacional para decir qué debe hacer un sistema. El **RS-NOM-02** presenta las dos marcas
ficticias y el **RS-NOM-02A** el proceso de nómina antes de hablar de computadoras. El
**RS-NOM-03** es el modelo de datos, el más importante para la materia. El **RS-NOM-04**
describe los casos de uso con sus caminos alternos, el **RS-NOM-05** la arquitectura y el
código, el **RS-NOM-06** los patrones de diseño, el **RS-NOM-07** el manual de usuario con
capturas, el **RS-NOM-08** el plan y los resultados de las pruebas y el **RS-NOM-09** el
catálogo de los catorce tipos de diagrama UML (*Unified Modeling Language*, el lenguaje
estándar de dibujos para software). El **Anexo A1** es el diccionario de datos, generado
leyendo la base misma, y el **Documento Maestro** une todo en un volumen con índice general.

**La familia escolar** vive en `escolar/` y está escrita para aprender. El **E-01,
Fundamentos de nómina**, explica desde cero qué es el sueldo bruto, la UMA, el ISR y el IMSS.
El **E-02, Guía para principiantes**, cuenta cómo se construyó Raya con analogías de una casa.
La **Bitácora** registra, hora por hora, las decisiones y los errores encontrados. Este
documento es el **E-03**. Junto a ellos está la carpeta `fuentes_oficiales/` con las leyes
descargadas de la Cámara de Diputados y los archivos técnicos del SAT.

**Los diagramas** viven en `diagramas/`, agrupados por familia con una letra: P de proceso, U
de UML, C de modelo conceptual, R de modelo relacional, N de navegación, W de bocetos de
pantalla y, desde hoy, X de exposición.

# 3. Raya en una página

**Qué es.** Raya es un sistema de nómina: el programa que calcula cuánto se le paga a cada
trabajador, descuenta lo que la ley obliga a descontar, le avisa al banco, genera el recibo
oficial ante el SAT (Servicio de Administración Tributaria, la oficina que cobra los
impuestos) y se lo manda al trabajador por correo. Lo usa una empresa ficticia, Teocintle
Panadería, cuya razón social es Molinos y Hornos Teocintle, S.A. de C.V.

**De dónde sale el nombre.** Antes de las computadoras, en haciendas y talleres se llevaba la
*lista de raya*: un cuaderno donde cada renglón era lo que se le debía a un trabajador y se le
"rayaba" al pagarle. Raya es ese cuaderno, pero con tres leyes revisando cada renglón.

**Cómo funciona, en una frase.** Cada semana el sistema junta quién vino a trabajar y cuántas
horas, aplica las reglas de la ley a esos datos, pide permiso a la Dirección para pagar, paga,
firma los recibos ante el SAT y los entrega. Todo queda guardado en una base de datos que no
deja hacer trampa ni por error.

**Por qué es un buen proyecto para una materia de bases de datos.** Porque la nómina es casi
pura información con reglas estrictas. Hay datos que cambian cada año (el salario mínimo),
datos que no se pueden borrar durante cinco años (los recibos fiscales), datos que deben
estar escondidos (las contraseñas), relaciones de muchos a muchos (un recibo con muchos
conceptos y un concepto en muchos recibos) y procesos con un orden obligatorio (no se paga lo
que no se autorizó). Cada uno de esos problemas se resolvió con una herramienta de bases de
datos, y eso es lo que se presume.

**Qué pasaría si no existiera.** La empresa haría la nómina en Excel. Excel no se queja si
alguien escribe un RFC (Registro Federal de Contribuyentes, la clave fiscal de cada persona)
con una letra de menos, si se borra a un trabajador con todos sus recibos o si el mismo
empleado captura y aprueba sus propias horas extra. Raya existe para que esas cosas sean
imposibles, no solo improbables.

**La analogía que lo resume.** Excel es una libreta en la que cualquiera escribe lo que
quiere; Raya es una ventanilla de banco: hay un orden, cada quien tiene su función, todo
queda registrado y la bóveda tiene su propia cerradura.

# 4. Teocintle y las siete personas que usan el sistema

**La empresa.** Teocintle Panadería nació en Puebla en 2015. Tiene una planta de producción
que trabaja de noche, tres sucursales (Centro, Angelópolis y Cholula) y su propio reparto. Son
40 trabajadores: 35 cobran cada semana (producción, reparto y sucursales) y 5 cada quincena
(administración). Tiene sindicato, así que a parte del personal se le descuenta una cuota
sindical. El nombre viene del teocintle, la planta silvestre de la que se domesticó el maíz.

**Qué es un rol.** Un rol es un sombrero con permisos: no se le dan permisos a Juan o a María,
sino al sombrero de "Recursos Humanos", y quien se lo pone puede hacer lo que ese sombrero
permite. A esto se le llama RBAC (*Role-Based Access Control*, control de acceso basado en
roles). Si alguien cambia de puesto, se le cambia el sombrero y no hay que revisar permiso por
permiso.

**Los siete roles.** El **Proveedor** es el soporte técnico de Raya: registra a la empresa al
instalar y luego casi no vuelve. La **Dirección** autoriza cada nómina antes de pagarla y puede
verlo todo. **Recursos Humanos** da de alta a los trabajadores, maneja contratos, catálogos y
prestaciones, y aprueba las incidencias. **Nóminas** calcula, revisa, paga, timbra y cierra
cada periodo. El **Supervisor** captura las incidencias solo de su área (faltas, horas extra,
permisos). **Finanzas** consulta los costos. El **Empleado** ve únicamente sus propios
recibos.

**Por qué tantos.** Por la separación de funciones, una regla clásica de control interno:
quien captura no aprueba, quien calcula no autoriza y quien autoriza no timbra. Es la misma
razón por la que en un banco el cajero que cuenta el dinero no es quien firma el retiro. Si
una sola persona pudiera hacerlo todo, podría inventarse horas extra, aprobarlas, pagárselas y
nadie se daría cuenta.

**Qué pasaría si no.** Un error o una trampa no tendría un segundo par de ojos. En Raya la
separación no es solo una costumbre: la base de datos tiene una regla que rechaza una
incidencia cuya persona que aprueba sea la misma que la capturó. Aunque alguien quisiera
saltársela, la base no lo deja.

**Dónde está.** Los roles y lo que ve cada uno están en el manual (RS-NOM-07, sección 1.3);
los actores y sus casos de uso, en el RS-NOM-04 y en los diagramas U08a y U08b.

# 5. La semana de nómina, paso a paso

**Qué es un periodo.** Es el lapso que se paga de una sola vez: una semana para la mayoría, una
quincena para administración. Cada periodo recorre el mismo camino, como un expediente que
pasa de escritorio en escritorio. La Figura P3 lo dibuja.

**De lunes a domingo, la asistencia.** Cada trabajador trae un gafete con un código QR (*Quick
Response*, el cuadrito de puntos que lee la cámara). Al entrar y salir lo pasa por un escáner
que va llenando una hoja de Excel. El supervisor importa ese archivo a Raya, que lo convierte
en un registro de jornada y propone incidencias: "llegó tarde", "trabajó dos horas de más",
"no registró salida". El supervisor las revisa y las confirma o corrige.

**El jueves, la aprobación.** Recursos Humanos revisa las incidencias de todas las áreas y las
aprueba o rechaza. Solo las aprobadas entran al cálculo.

**El viernes temprano, el cálculo.** Nóminas pide a Raya la prenómina: el borrador de todos los
recibos del periodo. El motor de cálculo aplica la ley a cada trabajador y deja el detalle de
cada importe con su fórmula, para que cualquiera pueda revisar de dónde salió.

**El viernes al mediodía, la autorización.** La Dirección ve el resumen y autoriza el pago o
lo rechaza con un motivo; si lo rechaza, el periodo regresa a Nóminas para recalcularse.

**El viernes en la tarde, el pago y el timbrado.** Raya genera la dispersión bancaria, que es
el archivo con la lista de cuánto depositar a cada cuenta, y timbra los recibos: los firma y
los envía al PAC (se explica en la sección 7) para que queden registrados ante el SAT.

**El sábado, la entrega; el lunes, el cierre.** Cada trabajador recibe por correo su recibo
en PDF y en XML. El lunes siguiente Nóminas cierra el periodo, y a partir de ahí nadie puede
modificarlo.

**Por qué ese orden es obligatorio.** El periodo tiene una máquina de estados: ABIERTO,
CALCULADO, EN AUTORIZACIÓN, AUTORIZADO, PAGADO, TIMBRADO y CERRADO, con una sola vuelta atrás
permitida (de RECHAZADO a CALCULADO). Es como un semáforo de trámite: no se puede pasar al
siguiente color sin pasar por el anterior.

**Qué pasaría si no.** Se podría pagar una nómina que nadie autorizó o corregir un recibo ya
entregado al SAT, y entonces el papel del trabajador y el registro del SAT dirían cosas
distintas. La máquina de estados vive en la base (Figura U10a), no solo en la pantalla.

# 6. Del sueldo bruto al neto: el cálculo

**Qué se calcula.** El sueldo bruto es todo lo que gana el trabajador; el neto es lo que de
verdad le llega a la cuenta. En medio hay **percepciones** (lo que suma: sueldo, horas extra,
premios, vales) y **deducciones** (lo que resta: impuestos, seguro social, créditos, cuotas).

**Un recibo real de la demostración.** Regina Torres, empleada T0008, es maestra panadera
sindicalizada y gana 600 pesos diarios. En la semana 42 de 2026 trabajó 7 días: su sueldo es
4,200. Le suman dos premios de 420, vales de despensa por 276.32 y la aportación de la empresa
a su fondo de ahorro por 210: en total, 5,526.32 de percepciones. Le restan 641.73 de ISR,
118.38 de IMSS, 420 al fondo de ahorro y 42 de cuota sindical: 1,222.11 de deducciones. Su
neto es 4,304.21. La base exige que esa resta cuadre al centavo.

**Las abreviaturas de ese recibo.** El **ISR** (Impuesto Sobre la Renta) es el impuesto que el
gobierno cobra sobre lo que ganas; se calcula con una tabla escalonada del SAT y, a los
sueldos bajos, se les resta el subsidio para el empleo. El **IMSS** (Instituto Mexicano del
Seguro Social) cobra cuotas para la atención médica, la incapacidad, el retiro y la
guardería; una parte la paga el trabajador y otra la empresa. Para calcularlas se usa el
**SDI** (salario diario integrado: el salario más la parte proporcional de aguinaldo,
vacaciones y prima vacacional), que en el caso de Regina es 660.18, y con él el **SBC**
(salario base de cotización, el SDI con su piso y su tope). Otros descuentos posibles son el
**INFONAVIT** (crédito para vivienda) y el **FONACOT** (crédito para consumo).

**La regla con la que se mide todo.** La **UMA** (Unidad de Medida y Actualización) vale
117.31 pesos diarios en 2026 y sirve como regla: muchos límites de la ley se dicen "en UMAs".
Por ejemplo, el aguinaldo no paga ISR hasta 30 UMAs; lo que pasa de ahí, sí.

**Cómo lo hace el programa.** El motor de cálculo es "puro": recibe números y devuelve
números, sin tocar la base ni la pantalla, como una calculadora que no sabe de dónde vienen
los datos. Todo el dinero se maneja como `Decimal` y no como `float`, porque en una
computadora 0.1 + 0.2 da 0.30000000000000004, y en un recibo eso es un centavo que no cuadra.

**Por qué así y qué pasaría si no.** Los valores de la ley (la UMA, el salario mínimo, las
tablas del ISR) cambian cada año. Si estuvieran escritos dentro del código, cada enero habría
que reprogramar. En Raya viven en tablas de parámetros por año: el próximo enero se agrega un
renglón y el código no se toca.

# 7. El CFDI: el recibo que firma el SAT

**Qué es.** El CFDI (Comprobante Fiscal Digital por Internet) es el recibo oficial: un archivo
XML (*eXtensible Markup Language*, texto con etiquetas que una computadora lee sin
ambigüedad) que dice quién pagó, a quién, cuánto y por qué. Para la nómina se usa la versión
4.0 con el complemento de nómina 1.2. El PDF que recibe el trabajador es solo la versión
bonita; el que vale ante la ley es el XML.

**Cómo se firma, en cuatro pasos.** Primero se arma el XML con los datos del recibo. Segundo,
se saca la **cadena original**: los valores importantes del XML, en un orden fijo, separados
por barras. El orden lo define el SAT en una hoja XSLT (*eXtensible Stylesheet Language
Transformations*, una receta para transformar un XML en otra cosa); Raya usa la hoja oficial,
no una imitación. Tercero, esa cadena se firma con el **CSD** (Certificado de Sello Digital, la
firma electrónica de la empresa que expide el SAT) usando RSA con SHA-256: RSA (de las
iniciales de sus inventores, Rivest, Shamir y Adleman) es el método de firma, y SHA-256
(*Secure Hash Algorithm* de 256 bits) produce la huella de la cadena que se firma. Cuarto, se
agrega la parte pública del certificado para que cualquiera compruebe la firma.

**La analogía.** Es como cerrar un sobre con sello de lacre: si alguien cambia un solo centavo
del XML, la cadena cambia, la huella cambia y el sello ya no coincide. El fraude se nota solo.

**El timbrado.** Después el XML viaja al **PAC** (Proveedor Autorizado de Certificación, una
empresa que el SAT autoriza para validar comprobantes). El PAC revisa que el XML cumpla el
esquema oficial, que el certificado sea válido y del emisor, que el sello corresponda y que
la fecha no tenga más de 72 horas. Si todo pasa, le agrega el **Timbre Fiscal Digital** con un
**UUID** (*Universally Unique Identifier*, un folio único en el mundo). Ese UUID es el número
con el que el SAT reconoce el recibo.

**Por qué el PAC es simulado.** Un PAC real cobra por cada timbre y exige una empresa real con
RFC registrado. Raya trae un PAC simulado que hace las mismas revisiones; los comprobantes
llevan la leyenda "SIN VALIDEZ FISCAL". Está escrito con la misma interfaz que tendría uno
real, así que cambiarlo es escribir otra clase con el mismo método `timbrar()`, como cambiar
un foco por otro del mismo socket.

**Cómo se sabe que está bien.** Los XML se validan contra los XSD (*XML Schema Definition*,
el molde oficial que dice qué etiquetas lleva un XML y en qué orden) que publica el SAT. Los 40
recibos de la demostración pasan sin errores, y un XML con el total alterado después de
firmarlo es rechazado.

# 8. La base de datos: cómo se guardó todo

**Qué es.** Una base de datos es un archivero; cada tabla es un cajón con fichas del mismo
tipo y cada renglón es una ficha. Raya usa PostgreSQL, un gestor de bases de datos relacional
y libre. Un DBMS (*Database Management System*, sistema gestor de bases de datos) es el
archivista que guarda las fichas, las encuentra y no deja meter fichas mal llenadas.

**Cómo se diseñó, en tres niveles.** Primero el **modelo conceptual** o E-R
(entidad-relación): se dibujan las cosas (empleado, contrato, recibo) y cómo se relacionan,
sin pensar en tablas, como el boceto de una casa. Luego el **modelo relacional**: cada entidad
se vuelve tabla, cada relación de uno a muchos se vuelve una llave foránea en el lado de
"muchos" y cada relación de muchos a muchos se vuelve una tabla puente. Por ejemplo, un recibo
tiene muchos conceptos y un concepto aparece en muchos recibos; se resuelve con la tabla
`recibo_concepto`, que además guarda el importe. Al final el **modelo físico**: el SQL
(*Structured Query Language*, el lenguaje con el que se le habla a la base) con tipos de dato,
restricciones e índices. Todo el modelo cabe en un solo diagrama, que se explica en la
sección siguiente.

**Las decisiones que conviene presumir.** Son **dos bases**: `nomina` para el negocio y
`nomina_acceso` para usuarios y contraseñas, como un banco que no guarda las llaves de las
cajas fuertes en el mismo cajón que los expedientes. Las llaves son **sustitutas** (un número
`id_` que nunca cambia) porque un RFC o una CURP (Clave Única de Registro de Población) pueden
corregirse, y una llave que cambia rompería todas las relaciones; aun así, RFC, CURP y NSS
(Número de Seguridad Social) son únicos. Los **parámetros van por año**. Nada se borra: un
empleado que se va recibe una **baja lógica**, un cambio de estado, porque sus recibos son
evidencia fiscal por cinco años. Y el salario no se sobrescribe: se guarda un **historial**,
porque el IMSS puede preguntar cuánto ganaba alguien en cualquier fecha.

**Los archivos no van dentro de la base.** Los XML, PDF y certificados se guardan en carpetas,
y la base guarda solo su ruta, su tamaño y su huella SHA-256. Es como una biblioteca: el
fichero dice en qué estante está el libro, pero no guarda el libro. Si los guardara, cada
respaldo pesaría lo que toda la biblioteca. Y la huella delata si alguien cambió un recibo
después de timbrarlo.

**Qué pasaría si no.** Con una sola base, un error en la parte de nómina podría exponer las
contraseñas; con llaves naturales, corregir un RFC rompería los recibos; borrando de verdad,
una auditoría del SAT encontraría recibos sin dueño.

# 9. El diagrama de la base: cómo leer la pata de gallo

**Qué es.** Un mapa de las 40 tablas de las dos bases y de cómo se unen. Cada recuadro es una
tabla, y el color de su encabezado dice a qué área pertenece. Esta es la versión
**simplificada**: solo trae las llaves (PK, *primary key*, llave primaria; FK, *foreign key*,
llave foránea; UQ, *unique*, valor único), porque son las que explican cómo se unen las
tablas. Las demás columnas, que se sobreentienden (nombres, fechas, importes), se resumen como
"+ N atributos". La versión **completa**, con todas las columnas y sus tipos, es la Figura R1
del Modelo de datos (RS-NOM-03).

**Cómo se lee.** Cada línea tiene una marca en cada punta, y se lee en la punta de la tabla de
la que se habla. Dos rayitas (`||`) son "exactamente uno"; una raya y un círculo (`|o`),
"cero o uno"; y la pata de gallo con círculo (`<o`), "cero o muchos". Entre `empresa` y
`empleado`, por ejemplo, la punta de empresa dice "uno" y la de empleado dice "muchos": una
empresa emplea a muchos trabajadores y cada trabajador es de una sola empresa. Es como leer un
árbol genealógico: el padre arriba, sus hijos abajo.

**Por qué así.** Un diagrama por área obliga a armar el rompecabezas en la cabeza; uno solo
muestra el todo. La tabla `archivo` aparece como atajo punteado junto a cada tabla que la usa,
porque sus nueve líneas duplicaban los cruces. **Qué pasaría si no:** con todas las columnas
en pantalla, nadie en el salón alcanzaría a leer las llaves.

![](../diagramas/datos/R2_modelo_simplificado.svg)

# 10. Las reglas que la base no deja romper

**La idea central.** La aplicación es la recepcionista que revisa los papeles; la base es la
bóveda, con cerradura propia. Aunque alguien se brinque a la recepcionista, por ejemplo
escribiendo una consulta a mano en pgAdmin, la bóveda no abre si no se cumple la regla. A eso
se le llama defensa en profundidad: varias capas que protegen lo mismo.

**Las restricciones CHECK.** Un `CHECK` es un guardia en la puerta del cajón que revisa cada
ficha antes de guardarla. En Raya revisan formatos (que un RFC, una CURP, un NSS o una CLABE
tengan la forma correcta; la CLABE, Clave Bancaria Estandarizada, son los 18 dígitos de una
cuenta), revisan la ley (que el aguinaldo de la política de la empresa no sea menor al mínimo
legal) y revisan la coherencia (que el neto sea percepciones menos deducciones y nunca
negativo).

**Los disparadores.** Un disparador, o *trigger*, es una alarma que suena sola cuando alguien
abre un cajón. Raya tiene tres familias: el de **auditoría**, que anota en una bitácora quién
cambió qué y cuándo en las tablas importantes; el de **periodo cerrado**, que impide tocar los
recibos de una nómina ya cerrada; y el de la **máquina de estados**, que rechaza saltos
prohibidos, como reabrir un periodo cerrado.

**Una historia real para contar.** Durante las pruebas, un script que entraba como
superusuario regresó por error un periodo CERRADO a ABIERTO. Se descubrió gracias a la
bitácora de auditoría. Desde entonces el disparador de la máquina de estados lo impide
incluso al superusuario, con el mensaje "Un periodo no puede pasar de CERRADO a ABIERTO".
Es buen ejemplo de que la auditoría sirve: el error dejó rastro.

**Los permisos.** La aplicación no se conecta como administrador sino con el usuario
`raya_app`, que solo puede hacer lo que le conceden las instrucciones `GRANT` (dar permiso) y
nada de lo que le quitan las `REVOKE` (quitar permiso). Es el principio de menor privilegio:
como darle al repartidor la llave de la bodega y no la de la caja fuerte. En particular,
`raya_app` no puede modificar ni borrar la bitácora de auditoría; la escribe el disparador con
permisos propios.

**Las relaciones con RESTRICT.** Todas las llaves foráneas del negocio usan `ON DELETE
RESTRICT`: si alguien intenta borrar un registro que tiene hijos, la base se niega, en vez de
arrastrar a los hijos en cascada.

**Qué pasaría si no.** Si las reglas vivieran solo en la aplicación, bastaría un error de
programación o una consulta manual para pagar un neto negativo, borrar el rastro o reabrir
una nómina ya timbrada. En una materia de bases de datos, esta sección es la que demuestra
que la base no es un simple almacén, sino la guardiana de las reglas.

# 11. La seguridad: contraseñas y permisos

**Qué se protege.** Dos cosas: que nadie entre con la cuenta de otro y que, una vez dentro,
nadie vea o haga más de lo que le toca.

**Hash no es cifrado.** Cifrar es meter algo en una caja fuerte: con la llave se recupera. Un
*hash* es pasar fruta por la licuadora: con el licuado puedes comprobar que era una manzana,
pero no puedes "deslicuarla". Raya guarda las contraseñas como hash con **Argon2id**, un
algoritmo hecho a propósito para ser lento y costoso, de modo que probar millones de
contraseñas sea impráctico. Para revisar una contraseña, Raya licúa lo que el usuario escribe
y compara licuados. Por eso nadie, ni el administrador, puede ver una contraseña. La base
además se niega a guardar algo que no empiece como un hash Argon2id.

**Cómo se defiende la entrada.** Tras cinco intentos fallidos, la cuenta se bloquea quince
minutos. Los mensajes de error no revelan si un correo existe o no, para no regalarle pistas a
quien intenta adivinar. Si alguien olvida su contraseña, recibe en su correo un código de seis
dígitos de un solo uso, que vence en quince minutos, admite tres intentos y también se guarda
como hash.

**Cómo se reparten los permisos.** Cada rol ve solo su menú; pero esconder un botón no basta,
porque alguien podría llegar a la acción por otro camino. Por eso cada servicio vuelve a
revisar el permiso antes de ejecutar, y la base revisa otra vez las reglas críticas. Un
hallazgo de las pruebas lo ilustra: la pantalla de inicio mostraba el costo total de la
nómina a cualquier rol, incluso a los empleados. Se corrigió en la pantalla y en el servicio,
con pruebas que lo verifican.

**Otras amenazas atendidas.** La inyección SQL, que consiste en escribir código SQL dentro de
un campo de captura para engañar a la base, se evita porque todas las consultas usan
parámetros y nunca pegan texto del usuario dentro de la instrucción. La llave del CSD se
guarda cifrada tal como la entrega el SAT, y su contraseña se pide al timbrar sin guardarse.
Los datos personales se tratan conforme a la LFPDPPP (Ley Federal de Protección de Datos
Personales en Posesión de los Particulares).

**Qué pasaría si no.** Si las contraseñas estuvieran en texto, quien robara un respaldo
tendría las de todos; y como la gente repite contraseñas, también las de su correo y su banco.
Por eso las credenciales, además, viven en su propia base.

**Las contraseñas de prueba.** Para la demostración existen usuarios de prueba, anotados en
`CONTRASENAS_DE_PRUEBA.md`. En la base solo está su hash; en una instalación real ese archivo
no existiría.

# 12. La aplicación por dentro

**Qué es.** Una aplicación de escritorio para Windows escrita en Python 3.12, con una interfaz
hecha en CustomTkinter (una biblioteca para hacer ventanas modernas en Python) inspirada en el
estilo de SAP Fiori, el diseño de pantallas del sistema empresarial SAP: tarjetas limpias,
colores por estado y cada rol con su propio inicio.

**Cómo está organizada: por capas.** Piensa en un restaurante. La **interfaz** (`ventanas/`)
es el mesero: toma el pedido, lo muestra bonito y avisa, pero no cocina. Los **servicios**
(`raya/empleados.py`, `nomina.py` y compañía) son el gerente: revisan si el cliente puede
pedir eso, abren la transacción y dan las órdenes. El **motor de cálculo** (`calculo.py`) es
el cocinero que solo sabe de recetas: recibe ingredientes y devuelve platos, sin saber quién
los pidió. Y la **base de datos** es la despensa con candado.

**Qué es una transacción.** Es un "todo o nada": como un cajero que entrega todo el cambio o no
entrega nada. El alta de un empleado guarda al mismo tiempo su ficha, su contrato, su salario
y su cuenta; si algo falla a la mitad, no queda un empleado sin contrato. Lo mismo pasa con el
cálculo del periodo y con el timbrado de cada recibo.

**Por qué así.** Porque cada capa se puede cambiar sin romper las otras. Si mañana la ley
cambia, se toca el cocinero; si se quiere una interfaz web, se cambia el mesero; si se
contrata un PAC real, se cambia un solo módulo. Las piezas que hoy son simuladas (el PAC y el
buzón de correo de prueba) tienen la misma forma que las reales, y la configuración (conexión,
almacén y correo) vive en un archivo `raya.ini`, fuera del código.

**El código se escribió para leerse.** Nombres completos en español
(`salario_base_de_cotizacion`, no `sbc`), un comentario al inicio de cada función que explica
el porqué y el artículo de ley, `if` y `for` explícitos en lugar de líneas ingeniosas y
funciones cortas con un solo propósito. Son prácticas del libro *Clean Code* (código limpio).

**Cómo llega a otra computadora.** PyInstaller convierte el programa en un ejecutable
`Raya.exe` que no necesita Python instalado, e Inno Setup arma el instalador. Se instala sin
permisos de administrador, puede crear las bases (con la demostración o vacías) y trae un
modo de diagnóstico, `Raya.exe --diagnostico`, que revisa la conexión a las dos bases y los
archivos necesarios.

**Qué pasaría si no.** Con el cálculo mezclado con las ventanas, probar una regla de la ley
exigiría abrir la aplicación y hacer clics; con capas, una prueba llama al cocinero directo
con una receta escrita a mano.

# 13. Cómo se comprobó que funciona

**Qué es una prueba automática.** Es un programa que revisa a otro programa. Por ejemplo: "si
un panadero gana 450 diarios y trabaja 7 días, su sueldo debe ser 3,150". Raya tiene 73
pruebas escritas con **pytest**, la herramienta estándar de pruebas en Python; se corren con un
solo comando y en segundos dicen si algo se rompió.

**Cómo se escribieron.** Al revés de lo que parece cómodo: primero se hizo la cuenta con
calculadora, leyendo la ley, y luego se le exigió al programa dar lo mismo. Si se copiara lo
que el programa calcula, la prueba solo confirmaría sus propios errores, como un alumno que
se califica su examen con sus propias respuestas.

**Qué cubren.** Veinticinco revisan el motor de cálculo (vacaciones, factor de integración,
ISR, subsidio, horas extra dobles y triples, cuotas del IMSS, INFONAVIT, aguinaldo y PTU).
Otras revisan los dígitos verificadores de RFC, CURP, NSS y CLABE; el checador (turnos
nocturnos, lecturas dobles, salidas sin registrar); el CFDI contra los esquemas del SAT; el
bloqueo y la recuperación de contraseña; que cada rol vea solo lo suyo; y el ciclo completo de
una semana, con rechazo y recálculo. La **PTU** (participación de los trabajadores en las
utilidades, el reparto anual de ganancias que manda la ley) se prueba con sus exclusiones:
por ejemplo, la dirección no participa.

**Los errores que encontraron.** Esta es la parte que más convence en una exposición, porque
demuestra que las pruebas sirven. El descuento de INFONAVIT en "veces UMA" usaba la UMA
mensual en vez de la diaria; se notó porque un recibo semanal salió con un neto anormalmente
bajo, de 749 pesos. Una prueba escrita mal esperaba que el aguinaldo proporcional estuviera
exento, y fue el código el que tenía razón: 4,487.67 rebasa los 30 UMAs. Y la pantalla de
inicio que enseñaba costos a quien no debía.

**Más allá de las pruebas.** Se corrió la demostración completa de dos periodos: 35 recibos
semanales y 5 quincenales calculados, autorizados, dispersados en seis bancos y en efectivo,
timbrados y cerrados. Los 40 XML se validaron contra los esquemas oficiales. Se fotografiaron
las 18 pantallas para revisarlas a ojo, y el instalador se probó en modo silencioso.

**Qué pasaría si no.** Una nómina mal calculada no se nota hasta que un trabajador reclama o
el SAT multa. Las pruebas encuentran el error antes de que llegue a una persona. El detalle
está en el RS-NOM-08.

# 14. Cómo se trabajó: método y versiones

**La metodología híbrida.** Se mezclaron dos formas de trabajar. **Cascada** para los
requerimientos: se fijan de una vez al principio, porque casi todo está escrito en la ley y la
ley no cambia de un día para otro. **Scrum**, un método de vueltas cortas en el que se
construye un poco, se muestra y se corrige, para la construcción, porque los valores cambian
cada año y el cliente pide ajustes al ver el sistema. Es como planear un viaje: la ruta se
decide antes de salir, pero en el camino se ajusta dónde comer.

**Cada vuelta del trabajo.** Se toma un requerimiento del SRS, se escribe primero su prueba, se
escribe el código más simple que la pase, se limpia para que se lea bien, se actualizan el
diagrama y la bitácora, y se guarda. Los requerimientos llevan claves: RF (requerimiento
funcional, algo que el sistema hace), RN (regla de negocio, casi siempre un artículo de ley) y
RNF (requerimiento no funcional, una cualidad como la seguridad o la rapidez). Una matriz de
trazabilidad liga cada uno con el código y la prueba que lo cumplen.

**El control de versiones con Git.** El repositorio es el cuaderno del proyecto con todas sus
versiones. Cada *commit* es una foto del cuaderno con una nota de qué cambió. Hay tres tipos de
rama: `main` (lo entregado), `develop` (lo integrado) y una rama `fase/` por cada fase, que es
una copia del cuaderno para trabajar sin estropear el original. Cada fase terminó con un *pull
request*, que es pedir que revisen la copia antes de pasarla al cuaderno principal; hubo cinco,
y sus descripciones están en `profesional/pull_requests/`.

**Las convenciones.** Las versiones siguen SemVer (*Semantic Versioning*): tres números,
MAYOR.MENOR.PARCHE. El primero sube cuando algo deja de ser compatible, el segundo cuando se
agrega una función y el tercero cuando se corrige un error; por eso la entrega es la 1.0.0 y lo
que sigue es la 1.1.0. Los mensajes de commit siguen *Conventional Commits*: empiezan con
`feat:` si agregan algo, `fix:` si corrigen, `docs:` si son documentación. Las versiones
viejas de los documentos no se borran: se mueven a `Workbench/trashcan` con un sufijo `_v1`,
`_v2`.

**La bitácora.** Cada decisión y cada error quedaron anotados con su hora, que coincide con la
del historial de Git. Sirve como diario de obra: si alguien pregunta por qué algo se hizo de
cierta forma, la respuesta está fechada.

**Qué pasaría si no.** Sin control de versiones, un cambio que rompe algo no tiene vuelta
atrás; sin bitácora, en un mes nadie recuerda por qué el INFONAVIT se calcula con la UMA
diaria.

# 15. Lo que falta y las preguntas difíciles

**Lo que falta, dicho con honestidad.** La versión 1.1.0 tiene anotados: el finiquito y la
liquidación, comparar un periodo contra el anterior, importar empleados desde Excel, adjuntar
el expediente, cancelar un CFDI (la base ya tiene el estado CANCELADO, falta la pantalla y el
proceso) y los acumulados anuales con el reporte de impuestos por enterar. Decir lo que falta
no resta: demuestra que se sabe dónde está el límite.

**"¿Por qué PostgreSQL y no MySQL o SQL Server?"** Porque es libre, cumple muy bien el estándar
SQL y permite justo lo que el proyecto necesitaba: disparadores en el lenguaje PL/pgSQL,
índices únicos parciales (por ejemplo, "un solo contrato vigente por empleado" sin borrar los
anteriores) y roles con permisos finos.

**"¿Por qué no hay llaves foráneas entre las dos bases?"** Porque PostgreSQL no las permite
entre bases distintas. Los dos puntos de contacto se validan en la aplicación y están
documentados en el diccionario de datos. Es el precio de la separación, y se paga a
sabiendas.

**"¿Esto timbra de verdad?"** No. El PAC es simulado y los recibos dicen "SIN VALIDEZ FISCAL".
Pero hace las mismas revisiones que uno real, firma con el algoritmo real y los XML pasan los
esquemas oficiales del SAT. Conectarlo a uno real es cambiar un módulo.

**"¿Qué pasa si cambia la ley?"** Si cambian los valores (UMA, salario mínimo, tablas), se
agrega un renglón en las tablas de parámetros del año. Si cambia una regla, se cambia una
función del motor de cálculo, cuya versión se guarda en cada periodo calculado para saber con
qué reglas se hizo. La reforma de 40 horas, que reduce la jornada año con año hasta 2030, ya
está prevista así.

**"¿Por qué no borrar a un empleado que se va?"** Porque sus recibos son evidencia fiscal por
cinco años según el artículo 30 del CFF (Código Fiscal de la Federación). Se hace baja lógica.

**"¿Quién escribió el sistema?"** La respuesta acordada en todos los documentos: el análisis,
el diseño y la construcción los hizo Claude Opus 5.5 (Anthropic) y tú actuaste como el cliente,
el Director General de Teocintle, que respondió la entrevista y tomó las decisiones. Conviene
decirlo con naturalidad y, sobre todo, poder explicar cada decisión, que es para lo que sirve
este documento.

# 16. Antes de exponer: preparar la demostración

**Por qué preparar.** Una demostración en vivo es como un truco de magia: se ve espontánea
porque se ensayó. Lo que más falla no es el programa sino el entorno: la base apagada, la
red, una ventana que no abre.

**La noche anterior.** Enciende PostgreSQL, que no arranca solo en la mini PC. Después, desde
la carpeta del proyecto, deja la demostración como nueva con
`.\herramientas\reconstruir_demo.ps1`. Ese script recrea las dos bases, calcula, autoriza,
timbra y cierra la semana 42 y la quincena 19, y deja abierta la semana 43, que es la que vas
a calcular en vivo. Corre también las pruebas con `python -m pytest pruebas -q` y confirma que
dicen 73 aprobadas.

**Qué tener abierto antes de empezar.** La aplicación (`correr.bat`) en la pantalla de inicio
de sesión; pgAdmin conectado a la base `nomina`, con una consulta lista; el diagrama
simplificado de la base (Figura R2) y la Figura P3 en pantalla completa; y el archivo `CONTRASENAS_DE_PRUEBA.md` a la mano, pero no
proyectado, porque trae contraseñas.

**El recorrido de la demostración.** Entra como Nóminas y calcula la semana 43: se ve el
desglose de cada recibo. Cambia a Dirección y autoriza. Regresa a Nóminas, genera la
dispersión y timbra: cada recibo recibe su UUID. Abre el PDF del recibo de Regina Torres
(T0008) y léelo en voz alta de arriba abajo: percepciones, deducciones y neto. Si sobra tiempo,
entra como Empleado y muestra que solo ve sus propios recibos, o como Supervisor y muestra que
solo ve su área.

**El golpe de efecto para bases de datos.** En pgAdmin, intenta regresar a ABIERTO un periodo
ya CERRADO con un `UPDATE periodo SET estado = 'ABIERTO' WHERE ...`. La base lo rechaza con el
mensaje del disparador. Es la prueba en vivo de la sección 10: la regla vive en la base, no en
la pantalla.

**El plan B.** Si algo falla en vivo, no improvises: abre el manual (RS-NOM-07), que tiene la
captura de cada pantalla, y cuenta el recorrido sobre las imágenes. Ten también a la mano el
PDF del documento maestro.

**El tiempo.** El guion de la siguiente página dura unos 18 minutos. Si te dan 10, conserva
las partes 1, 4, 5 y 6 y resume las demás en una frase cada una.

# 17. Guion de exposición

![](../diagramas/exposicion/X01_guion_de_exposicion.png)

# 18. Glosario de abreviaturas

| Sigla | Significa | Qué es |
|---|---|---|
| CFDI | Comprobante Fiscal Digital por Internet | El recibo oficial |
| CFF | Código Fiscal de la Federación | Guardar 5 años |
| CLABE | Clave Bancaria Estandarizada | 18 dígitos |
| CSD | Certificado de Sello Digital | Firma de la empresa |
| CURP | Clave Única de Registro de Población | Identidad |
| DBMS | Database Management System | El gestor |
| FONACOT | Fondo Nacional para el Consumo de los Trabajadores | Crédito de consumo |
| IMSS | Instituto Mexicano del Seguro Social | Seguro social |
| INFONAVIT | Instituto del Fondo Nacional de la Vivienda para los Trabajadores | Crédito de vivienda |
| ISR | Impuesto Sobre la Renta | Impuesto al sueldo |
| LFT, LSS, LISR | Ley Federal del Trabajo, Ley del Seguro Social, Ley del ISR | Las tres leyes |
| LFPDPPP | Ley Federal de Protección de Datos Personales en Posesión de los Particulares | Privacidad |
| NSS | Número de Seguridad Social | Número IMSS |
| PAC | Proveedor Autorizado de Certificación | Quien timbra |
| PTU | Participación de los Trabajadores en las Utilidades | Reparto anual |
| RBAC | Role-Based Access Control | Permisos por rol |
| RF, RN, RNF | Requerimiento funcional, regla de negocio, requerimiento no funcional | Claves del SRS |
| RFC | Registro Federal de Contribuyentes | Clave fiscal |
| RSA | Rivest, Shamir y Adleman | Método de firma |
| SAT | Servicio de Administración Tributaria | Cobra impuestos |
| SBC, SDI | Salario base de cotización, salario diario integrado | Salarios IMSS |
| SHA-256 | Secure Hash Algorithm de 256 bits | Huella digital |
| SQL | Structured Query Language | Idioma de la base |
| SRS | Software Requirements Specification | Requerimientos |
| UMA | Unidad de Medida y Actualización | 117.31 en 2026 |
| UML | Unified Modeling Language | Diagramas |
| UUID | Universally Unique Identifier | Folio fiscal |
| XML, XSD, XSLT | eXtensible Markup Language, XML Schema Definition, XSL Transformations | Formatos del CFDI |
