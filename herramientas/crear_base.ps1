# Crea (o vuelve a crear desde cero) la base `raya`.
#   .\herramientas\crear_base.ps1            vacía (solo catálogos)
#   .\herramientas\crear_base.ps1 -Demo      con la empresa de demostración (06_datos_demo.sql)
# BORRA la base raya si ya existe. Usa el usuario postgres; si pide contraseña, psql la pregunta.
param([switch]$Demo, [string]$Usuario = 'postgres', [string]$Servidor = 'localhost', [string]$CarpetaBd = '')
$ErrorActionPreference = 'Stop'
if (-not $CarpetaBd) { $CarpetaBd = Join-Path (Split-Path $PSScriptRoot) 'bd' }

# psql: en el PATH, o en las carpetas donde lo dejan el instalador oficial y scoop
$psql = (Get-Command psql -ErrorAction SilentlyContinue).Source
if (-not $psql) {
    $psql = Get-ChildItem "$env:ProgramFiles\PostgreSQL\*\bin\psql.exe", "$env:USERPROFILE\scoop\apps\postgresql\current\bin\psql.exe" `
        -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $psql) { throw 'No encontré psql. Instale PostgreSQL 16 o más reciente y vuelva a correr este script.' }

& $psql -h $Servidor -U $Usuario -q -v ON_ERROR_STOP=1 -d postgres -f (Join-Path $CarpetaBd '01_crear_base.sql')
if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear la base (¿PostgreSQL está encendido?)' }
$scripts = '02_tablas.sql', '03_reglas.sql', '04_vistas_y_permisos.sql', '05_catalogos.sql'
if ($Demo) { $scripts += '06_datos_demo.sql' }
foreach ($s in $scripts) {
    & $psql -h $Servidor -U $Usuario -q -v ON_ERROR_STOP=1 -d raya -f (Join-Path $CarpetaBd $s) | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Falló $s" }
}
Write-Host "Base raya lista$(if ($Demo) { ' con la demostración' })."
