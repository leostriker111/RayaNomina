# Crea (o vuelve a crear desde cero) la base `raya`.
#   .\herramientas\crear_base.ps1            vacía (solo catálogos)
#   .\herramientas\crear_base.ps1 -Demo      con la empresa de demostración (06_datos_demo.sql)
# Necesita psql en el PATH y el usuario postgres. BORRA la base raya si ya existe.
param([switch]$Demo, [string]$Usuario = 'postgres', [string]$Servidor = 'localhost')
$ErrorActionPreference = 'Stop'
$bd = Join-Path (Split-Path $PSScriptRoot) 'bd'
& psql -h $Servidor -U $Usuario -q -v ON_ERROR_STOP=1 -d postgres -f (Join-Path $bd '01_crear_base.sql')
if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear la base (¿PostgreSQL está encendido?)' }
$scripts = '02_tablas.sql', '03_reglas.sql', '04_vistas_y_permisos.sql', '05_catalogos.sql'
if ($Demo) { $scripts += '06_datos_demo.sql' }
foreach ($s in $scripts) {
    & psql -h $Servidor -U $Usuario -q -v ON_ERROR_STOP=1 -d raya -f (Join-Path $bd $s)
    if ($LASTEXITCODE -ne 0) { throw "Falló $s" }
}
Write-Host "Base raya lista$(if ($Demo) { ' con la demostración' })."
