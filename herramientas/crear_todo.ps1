<#
    Crea desde cero las dos bases de Raya, con parámetros 2026, catálogos y los datos
    de prueba de Teocintle Panadería.

        .\herramientas\crear_todo.ps1

    OJO: borra las bases nomina y nomina_acceso si existen.
#>
$raiz = Split-Path $PSScriptRoot -Parent
$bd   = Join-Path $raiz 'bd'
$env:PGCLIENTENCODING = 'UTF8'

& pg_isready -h localhost -q
if ($LASTEXITCODE -ne 0) {
    Write-Host 'PostgreSQL estaba apagado; lo prendo...'
    # Start-Process: con "& pg_ctl" PowerShell se queda esperando al servidor para siempre.
    Start-Process pg_ctl -ArgumentList 'start', '-D', "`"$env:PGDATA`"", '-l', "`"$env:PGDATA\..\postgres.log`"" -WindowStyle Hidden
    do { Start-Sleep -Milliseconds 500; & pg_isready -h localhost -q } while ($LASTEXITCODE -ne 0)
}

function Correr($base, $archivo) {
    Write-Host "== $archivo"
    & psql -U postgres -d $base -v ON_ERROR_STOP=1 -q -f (Join-Path $bd $archivo)
    if ($LASTEXITCODE -ne 0) { throw "Falló $archivo" }
}

python (Join-Path $PSScriptRoot 'generar_bancos_sql.py')
python (Join-Path $PSScriptRoot 'generar_datos_prueba.py')

Correr 'postgres'      '00_crear_bases.sql'
Correr 'nomina'        '01_nomina_esquema.sql'
Correr 'nomina'        '02_nomina_auditoria.sql'
Correr 'nomina_acceso' '03_acceso_esquema.sql'
Correr 'nomina'        '04_parametros_2026.sql'
Correr 'nomina'        '05_catalogos.sql'
Correr 'nomina'        '05b_bancos_sat.sql'
Correr 'nomina'        '06_datos_prueba.sql'
Correr 'nomina'        '07_vistas_y_permisos.sql'

python (Join-Path $PSScriptRoot 'crear_usuarios_prueba.py')
python (Join-Path $PSScriptRoot 'generar_csd_prueba.py')
Write-Host 'Listo.'
