<#
    Crea las dos bases de Raya en el PostgreSQL de esta computadora. Lo llama el
    instalador; también se puede correr a mano:

        powershell -ExecutionPolicy Bypass -File instalar_bd.ps1 -Modo Demo
        powershell -ExecutionPolicy Bypass -File instalar_bd.ps1 -Modo Vacia

    Demo   empresa Teocintle con 40 empleados, periodos, usuarios de prueba y CSD de prueba
    Vacia  solo el esquema, los parámetros legales y el usuario del Proveedor: la empresa
           se registra desde la aplicación (Configuración), como en una instalación real

    Necesita PostgreSQL 16 o más reciente y su usuario administrador "postgres".
    OJO: si las bases nomina y nomina_acceso ya existen, se BORRAN y se vuelven a crear.
#>
param([ValidateSet('Demo', 'Vacia')] [string] $Modo = 'Demo')

$ErrorActionPreference = 'Stop'
$aqui = $PSScriptRoot
$sql = Join-Path $aqui 'sql'
$env:PGCLIENTENCODING = 'UTF8'

function Buscar-Psql {
    $comando = Get-Command psql -ErrorAction SilentlyContinue
    if ($comando) { return $comando.Source }
    $candidatos = @(Get-ChildItem 'C:\Program Files\PostgreSQL\*\bin\psql.exe' -ErrorAction SilentlyContinue) +
                  @(Get-ChildItem "$env:USERPROFILE\scoop\apps\postgresql\current\bin\psql.exe" -ErrorAction SilentlyContinue)
    if ($candidatos) { return ($candidatos | Sort-Object FullName -Descending)[0].FullName }
    return $null
}

$psql = Buscar-Psql
Write-Host ''
Write-Host '  Raya · creación de las bases de datos' -ForegroundColor Cyan
Write-Host "  Modo: $Modo"
Write-Host ''
if (-not $psql) {
    Write-Host '  No encontré PostgreSQL (psql.exe). Instálalo desde https://www.postgresql.org/download/windows/' -ForegroundColor Yellow
    Write-Host '  y vuelve a correr este archivo desde la carpeta de instalación de Raya\instalacion.'
    Read-Host '  Enter para cerrar'
    exit 1
}
Write-Host "  PostgreSQL: $psql"
Write-Host '  Si te pide contraseña, es la del usuario "postgres" que pusiste al instalar PostgreSQL.'
Write-Host ''

$archivos = @('00_crear_bases.sql', '01_nomina_esquema.sql', '02_nomina_auditoria.sql', '03_acceso_esquema.sql',
              '04_parametros_2026.sql', '05_catalogos.sql', '05b_bancos_sat.sql')
if ($Modo -eq 'Demo') { $archivos += '06_datos_prueba.sql' }
$archivos += '07_vistas_y_permisos.sql'
if ($Modo -eq 'Demo') { $archivos += @('08_usuarios_prueba.sql', '09_csd_prueba.sql') }
else { $archivos += '08_proveedor.sql' }

foreach ($archivo in $archivos) {
    $base = 'postgres'
    Write-Host "  == $archivo"
    & $psql -U postgres -h localhost -d $base -v ON_ERROR_STOP=1 -q -f (Join-Path $sql $archivo)
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  Falló $archivo. Revisa el mensaje de arriba." -ForegroundColor Red
        Read-Host '  Enter para cerrar'
        exit 1
    }
}
Write-Host ''
Write-Host '  Listo. Usuarios y contraseñas de prueba: CONTRASENAS_DE_PRUEBA.md (en esta carpeta).' -ForegroundColor Green
if ($Modo -eq 'Vacia') {
    Write-Host '  Entra con soporte@raya.example / Soporte2026raya y registra la empresa en Configuración.'
    Write-Host '  El CSD de prueba está en la carpeta csd_de_prueba (contraseña 12345678a).'
}
Read-Host '  Enter para cerrar'
