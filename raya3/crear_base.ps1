# Crea (o vuelve a crear desde cero) la base `raya3`.
#
#   .\raya3\crear_base.ps1                  solo catálogos (conceptos, roles y permisos)
#   .\raya3\crear_base.ps1 -Demo            con la panadería de demostración
#   .\raya3\crear_base.ps1 -Demo -Cambios   y además vuelve a hacer todo lo que se hizo
#                                           desde la app (bd\cambios_app.sql)
#   .\raya3\crear_base.ps1 -Respaldo ruta.sql   la base vacía y encima un respaldo hecho
#                                           con el botón "Respaldo .sql" de la app
#
# BORRA la base raya3 si ya existe. Usa el usuario postgres; si pide contraseña, psql la pregunta.
param([switch]$Demo, [switch]$Cambios, [string]$Respaldo, [string]$Usuario = 'postgres', [string]$Servidor = 'localhost')
$ErrorActionPreference = 'Stop'
$carpeta = Join-Path $PSScriptRoot 'bd'

# psql: en el PATH, o donde lo dejan el instalador oficial y scoop
$psql = (Get-Command psql -ErrorAction SilentlyContinue).Source
if (-not $psql) {
    $psql = Get-ChildItem "$env:ProgramFiles\PostgreSQL\*\bin\psql.exe", "$env:USERPROFILE\scoop\apps\postgresql\current\bin\psql.exe" `
        -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $psql) { throw 'No encontré psql. Instale PostgreSQL 16 o más reciente.' }

function Correr($base, $archivo) {
    $ruta = if ([IO.Path]::IsPathRooted($archivo)) { $archivo } else { Join-Path $carpeta $archivo }
    & $psql -h $Servidor -U $Usuario -q -v ON_ERROR_STOP=1 -d $base -f $ruta | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Falló $archivo" }
}

if ($Respaldo -and $Demo) { throw 'Use -Respaldo o -Demo, no los dos: el respaldo ya trae todo.' }
Correr 'postgres' '01_crear_base.sql'
foreach ($s in '02_tablas.sql', '03_reglas_y_permisos.sql', '04_catalogos.sql') { Correr 'raya3' $s }
if ($Demo) { Correr 'raya3' '05_datos_demo.sql' }
if ($Respaldo) {
    Correr 'raya3' (Resolve-Path $Respaldo).Path
    Correr 'raya3' '07_ajustar_secuencias.sql'
}
if ($Cambios) {
    if (Test-Path (Join-Path $carpeta 'cambios_app.sql')) {
        Correr 'raya3' 'cambios_app.sql'
        Correr 'raya3' '07_ajustar_secuencias.sql'
    } else { Write-Host 'No hay cambios_app.sql todavía: la app no ha guardado nada.' }
}
Write-Host "Base raya3 lista$(if ($Demo) { ' con la demostración' })$(if ($Cambios) { ' y los cambios de la app' })."
