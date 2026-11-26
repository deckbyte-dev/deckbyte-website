# Rebuild the site and serve it locally on Windows.
#   .\dev.ps1          serve on port 3000
#   .\dev.ps1 8080     serve on a custom port
param([int]$Port = 3000)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install jinja2 markdown python-frontmatter pyyaml pygments
}

.\.venv\Scripts\python.exe build\build.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Serving dist/ at http://localhost:$Port"
.\.venv\Scripts\python.exe -m http.server $Port --bind 127.0.0.1 --directory dist
