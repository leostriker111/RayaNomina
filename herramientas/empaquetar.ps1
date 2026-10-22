<#
    Compila Raya a un ejecutable y arma su instalador.

        .\herramientas\empaquetar.ps1                 # versión del archivo VERSION
        .\herramientas\empaquetar.ps1 -Version 1.0.1

    Pasos:
      1. Ícono (SVG -> .ico de varios tamaños)
      2. Carpeta "instalacion": SQL, usuarios con hash, CSD y PAC de prueba
      3. PyInstaller: app\raya_app.py -> Raya.exe con todo lo que necesita
      4. Inno Setup: Raya-<versión>-instalador.exe

    Todo se compila en %LOCALAPPDATA%\RayaTaller y NO en la carpeta del proyecto:
    la carpeta del proyecto la sincroniza MEGA, y el sincronizador bloquea archivos
    mientras PyInstaller los escribe (falla con "Acceso denegado").
    Al final el instalador se copia a la carpeta instalador\ del proyecto.
#>
param([string] $Version = '')

$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot -Parent
if (-not $Version) { $Version = (Get-Content (Join-Path $raiz 'VERSION') -TotalCount 1).Trim() }
$taller = Join-Path $env:LOCALAPPDATA 'RayaTaller'
$instalacion = Join-Path $taller 'instalacion'
$iscc = Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe'
$env:PYTHONIOENCODING = 'utf-8'

Write-Host "== Raya $Version"
New-Item -ItemType Directory -Force $taller | Out-Null

Write-Host '== 1. Ícono'
python (Join-Path $PSScriptRoot 'hacer_icono.py')

Write-Host '== 2. Carpeta de instalación'
python (Join-Path $PSScriptRoot 'preparar_instalacion.py') $instalacion

Write-Host '== 3. PyInstaller'
$app = Join-Path $raiz 'app'
$icono = Join-Path $app 'recursos\raya.ico'
$datos = @(
    "--add-data", "$(Join-Path $raiz 'escolar\fuentes_oficiales\sat');sat",
    "--add-data", "$(Join-Path $raiz 'profesional\marca\logo_teocintle.png');marca",
    "--add-data", "$(Join-Path $app 'recursos');recursos"
)
python -m PyInstaller --noconfirm --clean --windowed --name Raya --icon $icono `
    --paths $app @datos `
    --collect-data customtkinter --collect-submodules psycopg --collect-binaries psycopg_binary `
    --hidden-import psycopg_binary --hidden-import psycopg_binary.pq --hidden-import psycopg_binary._psycopg `
    --hidden-import argon2 --hidden-import lxml.etree --hidden-import reportlab.graphics.barcode `
    --distpath (Join-Path $taller 'dist') --workpath (Join-Path $taller 'build') --specpath $taller `
    (Join-Path $app 'raya_app.py')
if ($LASTEXITCODE -ne 0) { throw 'Falló PyInstaller' }

Write-Host '== 4. Inno Setup'
$salida = Join-Path $taller 'salida'
& $iscc "/DVersion=$Version" "/DDist=$(Join-Path $taller 'dist\Raya')" "/DInstalacion=$instalacion" `
    "/DIcono=$icono" "/DSalida=$salida" (Join-Path $PSScriptRoot 'instalador.iss')
if ($LASTEXITCODE -ne 0) { throw 'Falló Inno Setup' }

$entrega = Join-Path $raiz 'instalador'
New-Item -ItemType Directory -Force $entrega | Out-Null
Copy-Item (Join-Path $salida "Raya-$Version-instalador.exe") $entrega -Force
$archivo = Get-Item (Join-Path $entrega "Raya-$Version-instalador.exe")
Write-Host ("== Listo: {0} ({1:N1} MB)" -f $archivo.FullName, ($archivo.Length / 1MB))
