<#
    Convierte TODOS los documentos del proyecto de Markdown a Word y PDF, y al final arma
    el documento maestro.

        .\herramientas\documentos.ps1

    El .md es la versión que se edita; el .docx (editable en Word) y el .pdf se generan.
#>
$raiz = Split-Path $PSScriptRoot -Parent
$md_word = Join-Path $raiz '..\..\..\Workbench\herramientas\md_word.py'
$env:PYTHONIOENCODING = 'utf-8'

python (Join-Path $PSScriptRoot 'diccionario_de_datos.py')
python (Join-Path $PSScriptRoot 'documento_maestro.py')

$documentos = @(Get-ChildItem (Join-Path $raiz 'profesional') -Filter *.md) +
              @(Get-ChildItem (Join-Path $raiz 'profesional\anexos') -Filter *.md) +
              @(Get-ChildItem (Join-Path $raiz 'escolar') -Filter *.md)
foreach ($documento in $documentos) {
    Write-Host "== $($documento.Name)"
    python $md_word a-word $documento.FullName --pdf | Select-Object -Last 1
}
