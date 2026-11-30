# Vuelve a generar todo case\generado desde el modelo conceptual, con brModelo (edicion CASE):
#   21 scripts SQL (raya_<manejador>.sql), MongoDB, Python, diccionario y la imagen del modelo logico.
#
#   .\case\regenerar.ps1
#
# Usa el puerto de control de brModelo (127.0.0.1:47800). Si brModelo no esta abierto, lo abre.
$ErrorActionPreference = "Stop"
$aqui = $PSScriptRoot
$puerto = "http://127.0.0.1:47800"
$salida = Join-Path $aqui "generado"

function Pedir($ruta, $cuerpo) {
    if ($null -eq $cuerpo) { return Invoke-RestMethod "$puerto$ruta" -TimeoutSec 90 }
    return Invoke-RestMethod -Method Post "$puerto$ruta" -Body ($cuerpo | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 90
}

function Guardar($nombre, $texto) {
    if (-not $texto) { throw "brModelo regreso vacio $nombre" }
    [IO.File]::WriteAllText((Join-Path $salida $nombre), $texto, [Text.UTF8Encoding]::new($false))
}

# 1. brModelo arriba (instalado, o el del taller de compilacion)
try { Pedir "/estado" | Out-Null } catch {
    $exe = Join-Path $env:LOCALAPPDATA "Programs\brModeloCASE\brModeloCASE.exe"
    $jar = Join-Path $env:LOCALAPPDATA "brModeloTaller\dist\brModelo.jar"
    if (Test-Path $jar) { Start-Process javaw -ArgumentList "-jar", "`"$jar`"", "--sin-preguntas" -WorkingDirectory (Split-Path $jar) }
    elseif (Test-Path $exe) { Start-Process $exe -ArgumentList "--sin-preguntas" }
    else { throw "No encuentro brModelo: instale Raya o compile con case\brModelo\compilar.ps1" }
    Pedir "/estado" | Out-Null          # el servidor espera a que la ventana termine de abrir
}

# 2. Conceptual -> logico
Pedir "/abrir" @{ ruta = (Join-Path $aqui "raya_conceptual.xml") } | Out-Null
$c = Pedir "/convertir" @{}
"Modelo logico: $($c.modelo.tablas.Count) tablas"

# 3. Un script por manejador
foreach ($m in (Pedir "/manejadores").manejadores) {
    Guardar "raya_$($m.id).sql" (Pedir "/sql?manejador=$($m.id)").texto
    "  raya_$($m.id).sql  ($($m.nombre))"
}

# 4. Lo demas
Guardar "raya_mongodb.js" (Pedir "/nosql").texto
Guardar "raya_modelo.py" (Pedir "/python").texto
Guardar "raya_diccionario.md" (Pedir "/diccionario").texto
Pedir "/imagen" @{ ruta = (Join-Path $salida "raya_logico.png") } | Out-Null
"Listo: $salida"
