<#
    Reinstala Raya desde GitHub en cualquier computadora, borrando la versión anterior.
    Se corre con UN comando (necesita `gh` con la sesión iniciada: gh auth login):

        iex ((gh api -H "Accept: application/vnd.github.raw" "repos/leostriker111/RayaNomina/contents/herramientas/reinstalar.ps1?ref=v2.0.0") -join "`n")

    Qué hace, en orden:
      1. cierra Raya y brModelo si están abiertos;
      2. desinstala la versión anterior (1.0 o 2.0) sin preguntar;
      3. borra las bases viejas (nomina y nomina_acceso de la 1.0, y raya);
      4. baja el instalador de la última versión publicada (GitHub Releases) y lo instala;
      5. crea la base raya con la demostración;
      6. si hay Python y Claude Code, registra el MCP de brModelo para que Claude lo maneje.
    Si PostgreSQL pide la contraseña del usuario postgres, la pregunta psql en esta ventana.
#>
# -Instalador: usar un .exe local en vez de bajarlo (para probar). -ConservarBasesViejas: no borra nomina/nomina_acceso.
param([string]$Instalador = '', [switch]$ConservarBasesViejas)
$ErrorActionPreference = 'Stop'
$repo = 'leostriker111/RayaNomina'
$appId = '{6C1E2A37-5B0D-4E61-9C2A-5F1A0B3C7D21}_is1'
$temporal = Join-Path $env:TEMP 'raya_reinstalar'

function Paso($texto) { Write-Host "`n== $texto" -ForegroundColor Cyan }

Paso '1. Cerrando Raya y brModelo'
Get-Process Raya, brModeloCASE -ErrorAction SilentlyContinue | Stop-Process -Force
Get-CimInstance Win32_Process -Filter "Name='javaw.exe'" | Where-Object CommandLine -match 'brModelo' |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }

Paso '2. Desinstalando la versión anterior'
$clave = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$appId"
if (Test-Path $clave) {
    $anterior = (Get-ItemProperty $clave).DisplayVersion
    $desinstalador = ((Get-ItemProperty $clave).UninstallString).Trim('"')
    Start-Process $desinstalador -ArgumentList '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART' -Wait
    Write-Host "Se quitó la versión $anterior"
} else { Write-Host 'No había una versión instalada.' }
Remove-Item "$env:LOCALAPPDATA\Programs\brModeloCASE" -Recurse -Force -ErrorAction SilentlyContinue

Paso '3. Borrando las bases de datos viejas'
$psql = (Get-Command psql -ErrorAction SilentlyContinue).Source
if (-not $psql) {
    $psql = Get-ChildItem "$env:ProgramFiles\PostgreSQL\*\bin\psql.exe", "$env:USERPROFILE\scoop\apps\postgresql\current\bin\psql.exe" `
        -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $psql) { throw 'No encontré PostgreSQL (psql). Instálelo (versión 16 o más) y vuelva a correr el comando.' }
$bases = if ($ConservarBasesViejas) { @('raya') } else { @('nomina', 'nomina_acceso', 'raya') }
foreach ($base in $bases) {
    & $psql -U postgres -d postgres -q -c "DROP DATABASE IF EXISTS $base WITH (FORCE);"
}

Paso '4. Bajando e instalando la última versión'
Remove-Item $temporal -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $temporal | Out-Null
if ($Instalador) { Copy-Item $Instalador $temporal } else { gh release download --repo $repo --pattern 'Raya-*-instalador.exe' --dir $temporal }
$exe = Get-ChildItem $temporal -Filter 'Raya-*-instalador.exe' | Select-Object -First 1
if (-not $exe) { throw 'No se pudo bajar el instalador de GitHub.' }
Start-Process $exe.FullName -ArgumentList '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/TASKS=escritorio' -Wait
Write-Host "Instalado: $($exe.Name)"

Paso '5. Creando la base raya con la demostración'
$raya = "$env:LOCALAPPDATA\Programs\Raya"
& (Join-Path $raya 'herramientas\crear_base.ps1') -Demo -CarpetaBd (Join-Path $raya 'bd')

Paso '6. MCP de brModelo para Claude (opcional)'
$python = Get-Command python -ErrorAction SilentlyContinue
$claude = Get-Command claude -ErrorAction SilentlyContinue
if ($python -and $claude) {
    & python -m pip install --user --quiet 'mcp>=2'
    $mcp = "$env:LOCALAPPDATA\Programs\brModeloCASE\mcp\brmodelo_mcp.py"
    & claude mcp remove brmodelo --scope user 2>$null | Out-Null
    & claude mcp add brmodelo --scope user -- python $mcp | Out-Null
    Write-Host 'MCP brmodelo registrado en Claude Code.'
} else { Write-Host 'Sin Python o sin Claude Code: se omitió el MCP (Raya y brModelo funcionan igual).' }

Remove-Item $temporal -Recurse -Force -ErrorAction SilentlyContinue
Paso 'Listo. Abra Raya o brModelo CASE desde el escritorio. Usuarios: CONTRASENAS_DE_PRUEBA.md'
