# Compila brModelo (edicion CASE) y deja brModelo.jar listo para usarse.
# Se compila FUERA de la carpeta sincronizada (MEGA/OneDrive bloquean archivos a medio escribir).
#   .\compilar.ps1            -> %LOCALAPPDATA%\brModeloTaller\dist\brModelo.jar
param([string]$Taller = "$env:LOCALAPPDATA\brModeloTaller")

$ErrorActionPreference = 'Stop'
$fuente = Join-Path $PSScriptRoot 'src'
$clases = Join-Path $Taller 'clases'
$dist = Join-Path $Taller 'dist'

Remove-Item $clases -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $clases, $dist, "$dist\lib" | Out-Null

# 1. Compilar todo el codigo Java (Java 21, con compatibilidad de lenguaje 8 como el original)
$archivos = Get-ChildItem $fuente -Recurse -Filter *.java | ForEach-Object { '"' + ($_.FullName -replace '\\','/') + '"' }
$lista = Join-Path $Taller 'archivos.txt'
Set-Content -Path $lista -Value $archivos -Encoding ascii
& javac -encoding UTF-8 --release 21 -nowarn -Xlint:none -d $clases -cp (Join-Path $PSScriptRoot 'lib\AbsoluteLayout.jar') "@$lista"
if ($LASTEXITCODE -ne 0) { throw "javac fallo" }

# 2. Copiar recursos (textos, imagenes, formularios) junto a las clases
Get-ChildItem $fuente -Recurse -File | Where-Object { $_.Extension -ne '.java' } | ForEach-Object {
    $destino = Join-Path $clases $_.FullName.Substring($fuente.Length + 1)
    New-Item -ItemType Directory -Force (Split-Path $destino) | Out-Null
    Copy-Item $_.FullName $destino
}

# 3. Empaquetar
$manifiesto = Join-Path $Taller 'manifest.txt'
Set-Content -Path $manifiesto -Encoding ascii -Value @(
    'Main-Class: principal.Aplicacao',
    'Class-Path: lib/AbsoluteLayout.jar',
    ''
)
& jar cfm (Join-Path $dist 'brModelo.jar') $manifiesto -C $clases .
if ($LASTEXITCODE -ne 0) { throw "jar fallo" }
Copy-Item (Join-Path $PSScriptRoot 'lib\AbsoluteLayout.jar') "$dist\lib\" -Force
Copy-Item (Join-Path $PSScriptRoot 'Ajuda.brMh'), (Join-Path $PSScriptRoot 'Template.brMt') $dist -Force
Write-Host "Listo: $dist\brModelo.jar"
