<# Gera uma pasta distribuível sem incluir .env ou dados pessoais. #>
$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $projectRoot
$pythonPath = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $pythonPath)) {
    throw "Execute run.bat primeiro para preparar o ambiente Python."
}
& $pythonPath -m pip install -r requirements-build.txt
if ($LASTEXITCODE -ne 0) { throw "Nao foi possivel instalar as ferramentas de build." }
# O cache também fica no projeto; não precisamos escrever em pastas do sistema.
$env:PYINSTALLER_CONFIG_DIR = Join-Path $projectRoot "build\pyinstaller-cache"
& $pythonPath -m PyInstaller --noconfirm --onedir --windowed --name BattlePrototype --distpath dist --workpath build --specpath build --add-data "$projectRoot\assets:assets" --add-data "$projectRoot\soundtrack:soundtrack" --add-data "$projectRoot\determination.ttf:." --collect-all google.genai --exclude-module google.genai.tests Main.py
if ($LASTEXITCODE -ne 0) { throw "O empacotamento falhou." }
Copy-Item -LiteralPath (Join-Path $projectRoot ".env.example") -Destination "dist\BattlePrototype\.env.example"
Write-Host "Pronto: dist\BattlePrototype\BattlePrototype.exe. Copie a pasta inteira."
