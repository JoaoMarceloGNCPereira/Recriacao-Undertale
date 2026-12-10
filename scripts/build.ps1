<# Instala o empacotador e gera a entrega Windows com o Python do projeto. #>
$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $projectRoot
$pythonPath = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $pythonPath)) {
    throw "Execute run.bat primeiro para preparar o ambiente Python."
}
& $pythonPath -m pip install -r requirements-build.txt
if ($LASTEXITCODE -ne 0) { throw "Nao foi possivel instalar as ferramentas de build." }
& $pythonPath -B scripts/build.py
if ($LASTEXITCODE -ne 0) { throw "O empacotamento ou sua verificacao falhou." }
