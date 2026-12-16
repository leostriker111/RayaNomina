<#
    Instala Raya 3.0 en cualquier computadora con Windows, con UN comando en PowerShell.

    Si el repositorio es público:
        irm https://raw.githubusercontent.com/leostriker111/RayaNomina/fase/11-version-3-correcciones/raya3/instalar.ps1 | iex

    Si es privado (necesita gh con la sesión iniciada: gh auth login):
        iex ((gh api -H "Accept: application/vnd.github.raw" "repos/leostriker111/RayaNomina/contents/raya3/instalar.ps1?ref=fase/11-version-3-correcciones") -join "`n")

    Qué hace, en orden:
      1. revisa que haya Python; si no hay, lo instala con winget (sin permisos de administrador);
      2. revisa que haya PostgreSQL; si no hay, lo instala con scoop (sin administrador y sin contraseña);
      3. enciende PostgreSQL si está apagado;
      4. instala psycopg y reportlab, lo único que la app necesita fuera de Python;
      5. baja la carpeta raya3 del repositorio a %USERPROFILE%\Raya3;
      6. crea la base raya3 con la panadería de demostración;
      7. deja en el escritorio un acceso a la app y otro al documento de Word.
    Si PostgreSQL ya estaba instalado con el instalador oficial, psql pide aquí la contraseña de postgres.
#>
$ErrorActionPreference = 'Stop'
$repo = 'leostriker111/RayaNomina'
# La rama de la 3.0: el mismo comando siempre baja lo más reciente
$version = 'fase/11-version-3-correcciones'
# Para probar en otra carpeta: $env:RAYA3_DESTINO = 'C:\algo' antes de correr el comando
$destino = if ($env:RAYA3_DESTINO) { $env:RAYA3_DESTINO } else { Join-Path $env:USERPROFILE 'Raya3' }

function Paso($texto) { Write-Host "`n== $texto" -ForegroundColor Cyan }

# Vuelve a leer el PATH del sistema y del usuario: lo que se acaba de instalar no aparece solo en esta ventana
function Refrescar-Path {
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}

# Devuelve la ruta real de python.exe, o nada. El "python" de la Microsoft Store es un atajo que no corre nada:
# por eso no basta con Get-Command, hay que pedirle que diga dónde vive.
function Buscar-Python {
    foreach ($candidato in @('python', 'py')) {
        try {
            $ruta = & $candidato -c "import sys; print(sys.executable)" 2>$null
            if ($LASTEXITCODE -eq 0 -and $ruta -and (Test-Path $ruta)) { return $ruta.Trim() }
        } catch { }
    }
    $instalado = Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe" -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending | Select-Object -First 1
    if ($instalado) { return $instalado.FullName }
}

# psql: en el PATH, o donde lo dejan el instalador oficial y scoop
function Buscar-Psql {
    $ruta = (Get-Command psql -ErrorAction SilentlyContinue).Source
    if ($ruta) { return $ruta }
    Get-ChildItem "$env:ProgramFiles\PostgreSQL\*\bin\psql.exe", "$env:USERPROFILE\scoop\apps\postgresql\current\bin\psql.exe" `
        -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}

Paso '1. Python'
$python = Buscar-Python
if (-not $python) {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { throw 'No hay Python ni winget. Instale Python 3.12 o más reciente desde python.org y vuelva a correr el comando.' }
    winget install -e --id Python.Python.3.13 --scope user --silent --accept-package-agreements --accept-source-agreements
    Refrescar-Path
    $python = Buscar-Python
    if (-not $python) { throw 'Se instaló Python pero no lo encuentro. Cierre esta ventana, abra otra y vuelva a correr el comando.' }
}
Write-Host "Python: $python"

Paso '2. PostgreSQL'
$psql = Buscar-Psql
if (-not $psql) {
    if (-not (Get-Command scoop -ErrorAction SilentlyContinue)) {
        Write-Host 'Instalando scoop (el gestor de programas que instala PostgreSQL sin administrador)...'
        Invoke-RestMethod https://get.scoop.sh | Invoke-Expression
        Refrescar-Path
    }
    scoop install postgresql
    Refrescar-Path
    $psql = Buscar-Psql
    if (-not $psql) { throw 'Se instaló PostgreSQL pero no encuentro psql. Cierre esta ventana, abra otra y vuelva a correr el comando.' }
}
Write-Host "psql: $psql"

Paso '3. Encendiendo PostgreSQL'
$bin = Split-Path $psql
& (Join-Path $bin 'pg_isready.exe') -h localhost -q
if ($LASTEXITCODE -ne 0) {
    $servicio = Get-Service 'postgresql*' -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($servicio) {
        # El instalador oficial lo deja como servicio de Windows; encenderlo puede pedir administrador
        Start-Service $servicio.Name
    } else {
        # scoop: el servidor no es servicio, se enciende a mano y escribe su bitácora junto a los datos
        $datos = [Environment]::GetEnvironmentVariable('PGDATA', 'User')
        if (-not $datos) { $datos = "$env:USERPROFILE\scoop\apps\postgresql\current\data" }
        # Con Start-Process y sin esperar: el servidor se queda vivo y, si su salida fuera a esta ventana,
        # PowerShell se quedaría esperándolo para siempre.
        Start-Process (Join-Path $bin 'pg_ctl.exe') -ArgumentList 'start', '-D', "`"$datos`"", '-l', "`"$(Join-Path $datos 'servidor.log')`"" -WindowStyle Hidden
    }
    # Se le dan hasta 90 segundos: si la última vez se apagó de golpe, primero revisa sus archivos
    foreach ($intento in 1..90) {
        & (Join-Path $bin 'pg_isready.exe') -h localhost -q
        if ($LASTEXITCODE -eq 0) { break }
        Start-Sleep -Seconds 1
    }
    if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL no quiso encender. Revise que nada más esté usando el puerto 5432.' }
}
Write-Host 'PostgreSQL encendido en localhost:5432'

Paso '4. psycopg (la base) y reportlab (los recibos PDF)'
& $python -m pip install --user --quiet --disable-pip-version-check 'psycopg[binary]' reportlab
if ($LASTEXITCODE -ne 0) { throw 'No se pudo instalar psycopg con pip.' }

Paso "5. Bajando Raya 3.0 ($version) a $destino"
$temporal = Join-Path $env:TEMP 'raya3_instalar'
Remove-Item $temporal -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $temporal | Out-Null
$zip = Join-Path $temporal 'raya.zip'
try {
    # Repositorio público: se baja directo, sin cuenta
    Invoke-WebRequest "https://api.github.com/repos/$repo/zipball/$version" -OutFile $zip -UseBasicParsing `
        -Headers @{ 'User-Agent' = 'instalar-raya3' }
} catch {
    # Repositorio privado: con la sesión de gh
    if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'El repositorio es privado y no hay gh. Instale gh y entre con: gh auth login' }
    $token = gh auth token
    Invoke-WebRequest "https://api.github.com/repos/$repo/zipball/$version" -OutFile $zip -UseBasicParsing `
        -Headers @{ Authorization = "Bearer $token"; 'User-Agent' = 'instalar-raya3' }
}
Expand-Archive $zip -DestinationPath $temporal
$bajada = Get-ChildItem $temporal -Directory | Select-Object -First 1
# Si ya había una instalación, se conserva lo que la app fue anotando
$cambios = Join-Path $destino 'bd\cambios_app.sql'
$guardado = $null
if (Test-Path $cambios) { $guardado = Get-Content $cambios -Raw -Encoding utf8 }
Remove-Item $destino -Recurse -Force -ErrorAction SilentlyContinue
Copy-Item (Join-Path $bajada.FullName 'raya3') $destino -Recurse
if ($guardado) { Set-Content $cambios $guardado -Encoding utf8 -NoNewline }
Remove-Item $temporal -Recurse -Force -ErrorAction SilentlyContinue

Paso '6. Creando la base raya3 con la demostración'
# scoop deja entrar a postgres sin contraseña; el instalador oficial no. Se prueba sin preguntar (-w)
# y, solo si hace falta, se pide UNA vez: si no, psql la pediría por cada archivo .sql.
& $psql -h localhost -U postgres -d postgres -w -q -c 'SELECT 1' 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    $clave = Read-Host 'Contraseña del usuario postgres' -AsSecureString
    $env:PGPASSWORD = [Net.NetworkCredential]::new('', $clave).Password
}
& (Join-Path $destino 'crear_base.ps1') -Demo
Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue

Paso '7. Accesos en el escritorio'
$escritorio = [Environment]::GetFolderPath('Desktop')
$shell = New-Object -ComObject WScript.Shell
$acceso = $shell.CreateShortcut((Join-Path $escritorio 'Raya 3.0.lnk'))
$acceso.TargetPath = Join-Path (Split-Path $python) 'pythonw.exe'
$acceso.Arguments = '"' + (Join-Path $destino 'app\raya.py') + '"'
$acceso.WorkingDirectory = Join-Path $destino 'app'
$acceso.Description = 'Raya 3.0 - nómina de Teocintle Panadería'
$acceso.Save()
$documento = $shell.CreateShortcut((Join-Path $escritorio 'Raya 3.0 - documento.lnk'))
$documento.TargetPath = Join-Path $destino 'documentos\Raya3_Correcciones.docx'
$documento.Save()

Paso "Listo. Abra 'Raya 3.0' desde el escritorio. Todo quedó en $destino (ver LEEME.md)."
