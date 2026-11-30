<#
    Arma el instalador de Raya 2.0 (incluye brModelo edición CASE).

        .\herramientas\empaquetar.ps1

    Pasos:
      1. Ícono de Raya
      2. PyInstaller: app\raya_app.py -> Raya.exe
      3. brModelo CASE: compila el .jar y lo empaqueta con su propio Java (jpackage),
         así la computadora donde se instale no necesita tener Java
      4. Inno Setup: Raya-<versión>-instalador.exe

    Todo se compila en %LOCALAPPDATA%\RayaTaller, NO en la carpeta del proyecto: la carpeta
    del proyecto la sincroniza MEGA y el sincronizador bloquea archivos a medio escribir.
#>
$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot -Parent
$version = (Get-Content (Join-Path $raiz 'VERSION') -TotalCount 1).Trim()
$taller = Join-Path $env:LOCALAPPDATA 'RayaTaller'
$iscc = Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe'
$env:PYTHONIOENCODING = 'utf-8'
Remove-Item (Join-Path $taller 'dist') -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $taller | Out-Null

Write-Host "== Raya $version · 1. Ícono"
python (Join-Path $PSScriptRoot 'hacer_icono.py')

Write-Host '== 2. PyInstaller'
$app = Join-Path $raiz 'app'
$icono = Join-Path $app 'recursos\raya.ico'
python -m PyInstaller --noconfirm --clean --windowed --name Raya --icon $icono --paths $app `
    --add-data "$(Join-Path $app 'recursos');recursos" `
    --collect-data customtkinter --collect-submodules psycopg --collect-binaries psycopg_binary `
    --hidden-import psycopg_binary --hidden-import psycopg_binary.pq --hidden-import psycopg_binary._psycopg `
    --hidden-import argon2 `
    --distpath (Join-Path $taller 'dist') --workpath (Join-Path $taller 'build') --specpath $taller `
    (Join-Path $app 'raya_app.py')
if ($LASTEXITCODE -ne 0) { throw 'Falló PyInstaller' }

Write-Host '== 3. brModelo CASE'
& (Join-Path $raiz 'case\brModelo\compilar.ps1') -Taller (Join-Path $taller 'brmodelo')
$jar = Join-Path $taller 'brmodelo\dist'
& jpackage --type app-image --name brModeloCASE --input $jar --main-jar brModelo.jar `
    --main-class principal.Aplicacao --app-version $version --vendor 'brModelo (GPL-3) - edicion CASE' `
    --add-modules 'java.desktop,java.xml,java.logging,java.prefs,java.datatransfer,jdk.httpserver,java.net.http,jdk.charsets,jdk.localedata' `
    --dest (Join-Path $taller 'dist')
if ($LASTEXITCODE -ne 0) { throw 'Falló jpackage' }

Write-Host '== 4. Inno Setup'
$salida = Join-Path $taller 'salida'
& $iscc "/DVersion=$version" "/DRaiz=$raiz" "/DDist=$(Join-Path $taller 'dist')" "/DIcono=$icono" "/DSalida=$salida" `
    (Join-Path $PSScriptRoot 'instalador.iss')
if ($LASTEXITCODE -ne 0) { throw 'Falló Inno Setup' }
$entrega = Join-Path $raiz 'instalador'
New-Item -ItemType Directory -Force $entrega | Out-Null
Copy-Item (Join-Path $salida "Raya-$version-instalador.exe") $entrega -Force
$archivo = Get-Item (Join-Path $entrega "Raya-$version-instalador.exe")
Write-Host ("== Listo: {0} ({1:N1} MB)" -f $archivo.FullName, ($archivo.Length / 1MB))
