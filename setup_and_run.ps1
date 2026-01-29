# Setup and run script for Ollama POC.
# Ensures Python, pip, and venv are installed and configured, then runs query_ollama.py.

$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot
$VenvPath = Join-Path $ProjectRoot ".venv"
$VenvScripts = Join-Path $VenvPath "Scripts"
$VenvPython = Join-Path $VenvScripts "python.exe"
$VenvPip = Join-Path $VenvScripts "pip.exe"
$MinPythonVersion = [version]"3.8.0"

function Write-Step { param([string]$Msg) Write-Host "`n==> $Msg" -ForegroundColor Cyan }
function Write-Ok { param([string]$Msg) Write-Host "  OK: $Msg" -ForegroundColor Green }
function Write-Fail { param([string]$Msg) Write-Host "  FAIL: $Msg" -ForegroundColor Red; exit 1 }

# --- 1. Find Python ---
Write-Step "Checking Python installation..."

$pythonCmd = $null
foreach ($c in @("python", "py", "python3")) {
    try {
        $out = & $c --version 2>&1
        if ($LASTEXITCODE -eq 0 -or $out) {
            $pythonCmd = if ($c -eq "py") { @("py", "-3") } else { @($c) }
            break
        }
    } catch { continue }
}

if (-not $pythonCmd) {
    Write-Fail "Python not found. Install from https://www.python.org/ and ensure 'python' is on PATH."
}

$versionStr = & $pythonCmd -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}')" 2>&1
if ($LASTEXITCODE -ne 0) { Write-Fail "Could not get Python version: $versionStr" }

$currentVersion = $null
if ([version]::TryParse($versionStr.Trim(), [ref]$currentVersion)) {
    if ($currentVersion -lt $MinPythonVersion) {
        Write-Fail "Python $versionStr found; $MinPythonVersion or newer required."
    }
    Write-Ok "Python $versionStr"
} else {
    Write-Fail "Could not parse Python version: $versionStr"
}

# --- 2. Check pip ---
Write-Step "Checking pip..."

$pipCheck = & $pythonCmd -m pip --version 2>&1
if ($LASTEXITCODE -ne 0) {
    $py = $pythonCmd -join " "
    Write-Fail "pip not available. Run: $py -m ensurepip --upgrade"
}
Write-Ok ($pipCheck -split "`n")[0]

# --- 3. Check venv ---
Write-Step "Checking venv module..."

$venvCheck = & $pythonCmd -c "import venv; print('venv OK')" 2>&1
if ($LASTEXITCODE -ne 0 -or $venvCheck -notmatch "venv OK") {
    Write-Fail "venv not available. Install Python with 'venv' (standard on python.org)."
}
Write-Ok "venv module available"

# --- 4. Ensure virtual environment ---
Write-Step "Ensuring virtual environment..."

if (-not (Test-Path $VenvPython)) {
    Write-Host "  Creating .venv..."
    & $pythonCmd -m venv $VenvPath
    if ($LASTEXITCODE -ne 0) { Write-Fail "Failed to create .venv" }
    Write-Ok "Created .venv"
} else {
    Write-Ok ".venv already exists"
}

# --- 5. Install requirements (if any uncommented) ---
$reqPath = Join-Path $ProjectRoot "requirements.txt"
if (Test-Path $reqPath) {
    $hasDeps = Get-Content $reqPath | Where-Object { $_ -match "^\s*[a-zA-Z0-9_-]+" -and $_ -notmatch "^\s*#" }
    if ($hasDeps) {
        Write-Step "Installing requirements..."
        & $VenvPip install -r $reqPath --quiet
        if ($LASTEXITCODE -ne 0) { Write-Fail "pip install -r requirements.txt failed" }
        Write-Ok "Requirements installed"
    }
}

# --- 6. Run query_ollama.py (unless --check-only) ---
$checkOnly = ($args -contains "--check-only")
if ($checkOnly) {
    Write-Step "Environment ready (--check-only, skipping run)."
    Write-Host "  Run: .\setup_and_run.ps1" -ForegroundColor Gray
    Write-Host "  Or:  .\.venv\Scripts\python.exe query_ollama.py [options]" -ForegroundColor Gray
    exit 0
}

Write-Step "Running query_ollama.py..."
$scriptPath = Join-Path $ProjectRoot "query_ollama.py"
$passArgs = $args | Where-Object { $_ -ne "--check-only" }
& $VenvPython $scriptPath @passArgs
