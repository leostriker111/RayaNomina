<#
    Deja la demostración como nueva: bases recreadas, semana 42 y quincena 19
    calculadas, autorizadas, timbradas y cerradas, y semana 43 abierta.

        .\herramientas\reconstruir_demo.ps1

    Borra los recibos, XML, PDF y correos generados antes (son datos de prueba).
#>
$raiz = Split-Path $PSScriptRoot -Parent
$env:PYTHONIOENCODING = 'utf-8'
foreach ($carpeta in @((Join-Path $raiz 'almacen\MHT150312QK8\2026'), (Join-Path $raiz 'buzon_pruebas'))) {
    if (Test-Path $carpeta) { Remove-Item -Recurse -Force $carpeta }
}
& (Join-Path $PSScriptRoot 'crear_todo.ps1') | Out-Null
python (Join-Path $PSScriptRoot 'demo_ciclo_completo.py') 1
python (Join-Path $PSScriptRoot 'demo_ciclo_completo.py') 2
