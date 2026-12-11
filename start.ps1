$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host ""
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "  Creative Studio - One-Click Local Launcher" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan

# 1. Detect Python
$pyCmd = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
    $pyCmd = "py"
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $pyCmd = "python"
} else {
    Write-Host "[ERROR] Python is not installed or not in PATH." -ForegroundColor Red
    Write-Host "Install Python 3.12 from https://www.python.org/downloads/ (check 'Add Python to PATH')." -ForegroundColor Yellow
    exit 1
}

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

# 2. Create virtual environment if missing
if (-not (Test-Path $venvPython)) {
    Write-Host "[1/4] Creating virtual environment (.venv)..." -ForegroundColor Yellow
    if ($pyCmd -eq "py") {
        & py -3 -m venv .venv
    } else {
        & python -m venv .venv
    }
}

# 3. Install dependencies if needed
$reqFile = Join-Path $PSScriptRoot "requirements.txt"
$stampFile = Join-Path $PSScriptRoot ".venv\.deps_hash"
$currentHash = (Get-FileHash $reqFile -Algorithm SHA256).Hash

if (-not (Test-Path $stampFile) -or ((Get-Content $stampFile -Raw).Trim() -ne $currentHash)) {
    Write-Host "[2/4] Installing required Python packages..." -ForegroundColor Yellow
    & $venvPython -m pip install --upgrade pip --quiet
    & $venvPython -m pip install -r $reqFile
    Set-Content -Path $stampFile -Value $currentHash -NoNewline
} else {
    Write-Host "[2/4] Dependencies already up to date." -ForegroundColor DarkGray
}

# 4. Run migrations & seed demo data if DB is empty
Write-Host "[3/4] Preparing database & demo content..." -ForegroundColor Yellow
& $venvPython manage.py migrate --noinput
if (Test-Path (Join-Path $PSScriptRoot "seed_demo.py")) {
    & $venvPython seed_demo.py
}

# 5. Open browser automatically & launch server
Write-Host ""
Write-Host "[4/4] Starting local server & opening browser..." -ForegroundColor Green
Write-Host "  Storefront : http://127.0.0.1:8000/" -ForegroundColor White
Write-Host "  Studio     : http://127.0.0.1:8000/studio/  (admin / admin1234)" -ForegroundColor White
Write-Host "  Customer   : http://127.0.0.1:8000/account/ (demo  / demo1234)" -ForegroundColor White
Write-Host "  Coupon     : WELCOME20 (20% OFF)" -ForegroundColor Yellow
Write-Host "  Stop       : Press Ctrl + C" -ForegroundColor DarkGray
Write-Host ""

Start-Job -ScriptBlock {
    Start-Sleep -Seconds 2
    Start-Process "http://127.0.0.1:8000/"
} | Out-Null

& $venvPython run.py
