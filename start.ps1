param([int]$Port = 8501)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
$StreamlitExe = Join-Path $Root ".venv\Scripts\streamlit.exe"
if (-not (Test-Path $StreamlitExe)) {
    throw "Virtual environment not found. Run python -m venv .venv and pip install -r requirements.txt first."
}
Write-Host "Starting Smart Resume Analyzer on http://localhost:$Port ..."
& $StreamlitExe run (Join-Path $Root "app.py") --server.port $Port --server.headless true
