# Vuelve a sacar todo el modelo de Raya 3.0 desde el generador:
#   raya3_conceptual.xml/.png  ->  raya3_logico.png  +  raya3_postgresql.sql
#
#   .\raya3\modelo\regenerar.ps1
#
# Usa brModelo edicion CASE (el que trae el arreglo de ENTIDAD DEBIL) por su puerto de control.
# Si no esta abierto, lo abre: el compilado en %LOCALAPPDATA%\brModeloTaller (case\brModelo\compilar.ps1).
$ErrorActionPreference = "Stop"
$aqui = $PSScriptRoot
$puerto = "http://127.0.0.1:47800"

function Pedir($ruta, $cuerpo) {
    if ($null -eq $cuerpo) { return Invoke-RestMethod "$puerto$ruta" -TimeoutSec 90 }
    return Invoke-RestMethod -Method Post "$puerto$ruta" -Body ($cuerpo | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 90
}

# 1. El dibujo conceptual sale del generador (atributos compuestos, entidades debiles, verbos)
python (Join-Path $aqui "generar_conceptual.py")

# 2. brModelo arriba
try { Pedir "/estado" | Out-Null } catch {
    $jar = Join-Path $env:LOCALAPPDATA "brModeloTaller\dist\brModelo.jar"
    if (-not (Test-Path $jar)) { throw "Compile primero brModelo con case\brModelo\compilar.ps1" }
    Start-Process javaw -ArgumentList "-jar", "`"$jar`"", "--sin-preguntas" -WorkingDirectory (Split-Path $jar)
    Pedir "/estado" | Out-Null
}

# 3. Conceptual -> imagen -> logico -> imagen + SQL
Pedir "/abrir" @{ ruta = (Join-Path $aqui "raya3_conceptual.xml") } | Out-Null
Pedir "/imagen" @{ ruta = (Join-Path $aqui "raya3_conceptual.png") } | Out-Null
$c = Pedir "/convertir" @{}
"Modelo logico: $($c.modelo.tablas.Count) tablas"
Pedir "/imagen" @{ ruta = (Join-Path $aqui "raya3_logico.png") } | Out-Null
[IO.File]::WriteAllText((Join-Path $aqui "raya3_postgresql.sql"), (Pedir "/sql?manejador=postgresql").texto, [Text.UTF8Encoding]::new($false))
"Listo: $aqui"
