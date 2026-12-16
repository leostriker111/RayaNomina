# Raya 3.0 · nómina de Teocintle Panadería, versión corregida

La 3.0 atiende las observaciones del profesor a la 2.0: un modelo de datos más correcto (atributos compuestos, entidades débiles, área–puesto directa con historial, prestaciones, seguridad aparte) y una aplicación **simple**: el CRUD de dos tablas con filtros y la función de la nómina.

La 2.0 completa (entrada con usuario, recibos PDF, timbrado, banco, correo) sigue en este repositorio, en la etiqueta `v2.0.0`, como **versión plus**.

El documento para entregar es [`documentos/Raya3_Correcciones.docx`](documentos/Raya3_Correcciones.docx): cada observación con lo que se hizo, el modelo, los diagramas, las 9 consultas con su resultado, las pantallas y las pruebas.

## Qué hay aquí

| Carpeta / archivo | Qué es |
|---|---|
| `bd/01` … `bd/04` | La base vacía: `raya3`, 17 tablas en dos esquemas (`public` = nómina, `seguridad` = acceso), reglas, permisos y catálogos |
| `bd/05_datos_demo.sql` | La empresa de demostración en INSERTs: 40 empleados, semana 49 de 2026 pagada |
| `bd/06_consultas.sql` | 9 consultas con su descripción (las del documento) |
| `bd/07_ajustar_secuencias.sql` | Pone los contadores de id después del último usado |
| `bd/cambios_app.sql` | **Lo escribe la app**: cada cosa que se hace en ella, en orden. No existe hasta que la app guarda algo |
| `crear_base.ps1` | Crea la base desde cero (ver abajo) |
| `app/raya.ui` | El diseño de las pantallas (Pygubu Designer) |
| `app/rayaui.py` | Código **generado** desde `raya.ui`. No se edita a mano |
| `app/raya.py` | La aplicación: hereda las pantallas y les pone la lógica |
| `app/datos.py` | Todo el SQL de la app, a la vista |
| `app/nomina.py` | El cálculo del pago (ISR, IMSS, prestaciones, descuentos) |
| `app/generar_pantallas.py` | Regenera `rayaui.py` sin abrir el diseñador |
| `modelo/` | El modelo para brModelo (conceptual y lógico), el SQL que genera, y los diagramas E-R |
| `pruebas/test_raya3.py` | 24 pruebas automáticas |
| `documentos/` | El documento de Word y su generador |

## Instalar en otra computadora con un comando

En PowerShell, en la computadora donde se va a presentar (el repositorio es público, no hace falta cuenta):

```powershell
irm https://raw.githubusercontent.com/leostriker111/RayaNomina/v3.1.0/raya3/instalar.ps1 | iex
```

Si algún día vuelve a ser privado (antes: `gh auth login`):

```powershell
iex ((gh api -H "Accept: application/vnd.github.raw" "repos/leostriker111/RayaNomina/contents/raya3/instalar.ps1?ref=fase/11-version-3-correcciones") -join "`n")
```

[`instalar.ps1`](instalar.ps1) se encarga de todo:
- instala Python (winget) y PostgreSQL (scoop) si faltan, ninguno de los dos pide administrador;
- enciende PostgreSQL e instala `psycopg`;
- baja esta carpeta a `%USERPROFILE%\Raya3` y crea la base con la demostración;
- deja dos accesos en el escritorio: la app y el Word.

Se puede volver a correr: rehace la base desde cero y conserva `bd/cambios_app.sql`.

## Cómo se corre

Se necesita PostgreSQL 16 o más reciente encendido y Python 3.12 o más reciente con `psycopg`. Las pantallas generadas son Tkinter puro: para correr la app no hace falta el diseñador, solo para cambiar las pantallas (`pip install pygubu-designer`).

```powershell
pip install "psycopg[binary]"
```

```powershell
.\raya3\crear_base.ps1 -Demo
```

```powershell
python raya3\app\raya.py
```

`crear_base.ps1` **borra** la base `raya3` si ya existe. Sus opciones:

| Comando | Deja |
|---|---|
| `crear_base.ps1` | La base vacía, con conceptos, roles y permisos |
| `crear_base.ps1 -Demo` | Más la panadería de demostración |
| `crear_base.ps1 -Demo -Cambios` | Más todo lo que se hizo desde la app (`bd/cambios_app.sql`) |
| `crear_base.ps1 -Respaldo archivo.sql` | La base vacía y encima un respaldo del botón *Respaldo .sql* |

La app se conecta como `raya_app` / `raya_app_2026` a `localhost:5432`. Para otra conexión: variables `RAYA3_SERVIDOR`, `RAYA3_PUERTO`, `RAYA3_BASE`, `RAYA3_USUARIO_BD`, `RAYA3_CONTRASENA`. Trabaja a nombre del usuario 2 (RH) para la bitácora; se cambia con `RAYA3_ID_USUARIO`.

## Usuarios de prueba

La app simple no tiene pantalla de entrada, pero el modelo de seguridad sí tiene usuarios (con la contraseña guardada como hash Argon2id). Son de la demostración, no de una empresa real:

| Correo | Rol | Contraseña |
|---|---|---|
| direccion@teocintle.example | DIRECCION | Direccion2026 |
| rh@teocintle.example | RH | RecursosH2026 |
| nominas@teocintle.example | NOMINAS | Nominas2026x |
| supervisor@teocintle.example | SUPERVISOR (también es el empleado E0004) | Supervisor2026 |

## Cómo se cambian las pantallas

1. Abrir el diseño: `pygubu-designer raya3\app\raya.ui`
2. Mover, agregar o quitar lo que se quiera. Si un botón llama a una función nueva, se escribe su nombre en *command* (por ejemplo `on_exportar`).
3. Guardar. El proyecto tiene "generar código al guardar": `rayaui.py` se vuelve a escribir solo. Sin el diseñador: `python raya3\app\generar_pantallas.py`.
4. Si hay una función nueva, se agrega en `raya.py` dentro de la clase `Raya`.

`rayaui.py` se sobrescribe cada vez; `raya.py` nunca. Por eso la lógica va solo en `raya.py`.

## Cómo se regenera lo demás

```powershell
python -m pytest raya3\pruebas
```

```powershell
python raya3\modelo\diagramas.py
```

```powershell
.\raya3\modelo\regenerar.ps1
```

```powershell
python raya3\documentos\hacer_documento.py
```

- Las **pruebas** vuelven a crear la base con la demostración (y al final la dejan así).
- **diagramas.py** dibuja los E-R leyendo la base (necesita Graphviz).
- **regenerar.ps1** vuelve a sacar el modelo conceptual, lo convierte en brModelo y guarda el SQL y las imágenes. Necesita la edición CASE de brModelo compilada (`case\brModelo\compilar.ps1`), que trae el arreglo de entidades débiles.
- **hacer_documento.py** vuelve a armar el Word con los resultados actuales de las consultas (necesita pandoc).
