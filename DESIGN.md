# Raya · diseño

## Mundo: "libro de raya"
El cuaderno de contabilidad de una panadería bien llevada: papel cálido, tinta oscura, una
sola tinta de acento color ladrillo de horno para lo que se hace (el botón principal y lo
seleccionado). Claro, porque se usa de día en una oficina.

## Color (tokens en app/pantallas/estilo.py)
| Token | Valor | Uso |
|---|---|---|
| PAPEL | #F5F1EA | fondo de trabajo |
| HOJA | #FFFDF9 | tablas y formularios |
| COSTURA | #E3DCD0 | líneas y bordes de 1 px |
| LOMO | #2A2320 | barra lateral (tinta café muy oscura) |
| LOMO_TEXTO | #E9E1D6 | texto en la barra lateral |
| TINTA | #231F1C | texto principal |
| TINTA_SUAVE | #6A6058 | texto secundario (contraste 5.6:1 sobre PAPEL) |
| LADRILLO | #9A3B26 | acción principal, selección |
| LADRILLO_OSCURO | #7C2E1D | hover de la acción principal |
| Estados | verde #2F6B3F, ámbar #8A5D0B, rojo #A12A2A, azul tinta #2E4A6B | solo para estados |

## Letra
Una sola familia: Segoe UI (la del sistema; en una herramienta de trabajo lo conocido es
virtud). Escala fija 1.2: 11 / 13 / 15 / 18 / 22. Cifras en columnas alineadas a la derecha.

## Reglas
- Sin íconos de adorno ni emojis; la navegación es texto.
- El color de estado solo marca estados (ABIERTO, AUTORIZADO, BAJA...). Lo normal va sin color.
- Bordes de 1 px; sin sombras de adorno.
- Una sola acción principal (ladrillo) por pantalla; las demás son secundarias (contorno).
