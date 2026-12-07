# Starts the SENSILICA simulator and opens it in the browser. Arguments go to `python -m sim` (--port N, --no-open, --no-reload).
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Test-Path ".venv")) { python -m venv .venv }
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
& $py -c "import numpy" 2>$null
if ($LASTEXITCODE -ne 0) { & $py -m pip install -q "numpy>=2.0" }
& $py -m sim @args
