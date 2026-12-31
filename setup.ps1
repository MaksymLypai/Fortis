# Fortis Desktop setup script (Windows)
# Usage:  right-click -> Run with PowerShell, or:  powershell -ExecutionPolicy Bypass -File setup.ps1
$ErrorActionPreference = "Stop"

function Invoke-Native {
    param([scriptblock]$Command)
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try { & $Command } finally { $ErrorActionPreference = $prev }
}

Write-Host ""
Write-Host "  Fortis - Cybersecurity Advisor : setup" -ForegroundColor Cyan
Write-Host "  ----------------------------------------" -ForegroundColor DarkGray

# 1. Python check. matplotlib 3.11.2 needs Python 3.11 or newer.
$supported = "^Python 3\.1[1-4]\."
$py = $null
foreach ($c in @("python", "py")) {
    try {
        $v = & $c --version 2>$null
        if ($v -match $supported) { $py = $c; break }
    } catch {}
}
if (-not $py) {
    Write-Host ""
    Write-Host "  [X] Python 3.11 to 3.14 not found." -ForegroundColor Red
    Write-Host "      Install it from https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "      IMPORTANT: tick 'Add python.exe to PATH' in the installer." -ForegroundColor Yellow
    Read-Host "  Press Enter to exit"
    exit 1
}
Write-Host "  [ok] $(& $py --version)"

# 2. venv
Set-Location $PSScriptRoot
$venvVersion = if (Test-Path ".venv\Scripts\python.exe") { & ".venv\Scripts\python.exe" --version 2>$null }
if ($venvVersion -notmatch $supported) {
    Write-Host "  [..] Creating virtual environment (one-time)..."
    & $py -m venv --clear .venv
    if ($LASTEXITCODE -ne 0) { Write-Host "  [X] venv creation failed" -ForegroundColor Red; Read-Host "  Press Enter to exit"; exit 1 }
} else {
    Write-Host "  [ok] Virtual environment exists"
}
$venvPy = ".\.venv\Scripts\python.exe"

# 3. dependencies (skipped when already present)
$probe = Invoke-Native { & $venvPy -c "import fastapi, chromadb, fitz, docx, pptx, openpyxl, reportlab, huggingface_hub, uvicorn, multipart, rank_bm25, matplotlib, webview, pytest" 2>$null }
if ($LASTEXITCODE -ne 0) {
    Write-Host "  [..] Installing dependencies (first run only, ~5 min)..."
    & $venvPy -m pip install --disable-pip-version-check -r requirements-dev.txt
    if ($LASTEXITCODE -ne 0) { Write-Host "  [X] Dependency install failed - check internet connection" -ForegroundColor Red; Read-Host "  Press Enter to exit"; exit 1 }
    Write-Host "  [ok] Dependencies installed"
} else {
    Write-Host "  [ok] Dependencies present"
}

# 4. llama-cpp-python: prebuilt CUDA wheel if GPU, else prebuilt CPU wheel
#    The version is pinned because newer prebuilt wheels (0.3.37 CUDA, 0.3.38
#    CPU) crash with an illegal instruction on CPUs without AVX-512.
#    engine.runtime_check confirms the build really runs, not just imports.
$llamaVersion = "0.3.36"
$wheelIndex = "https://abetlen.github.io/llama-cpp-python/whl"
$marker = Join-Path $PSScriptRoot ".llama-cuda-ok"

function Get-EngineMode {
    $mode = Invoke-Native { & $venvPy -m engine.runtime_check 2>$null }
    if ($LASTEXITCODE -eq 0) { return "$mode".Trim() }
    return ""
}

function Install-Engine {
    param([string]$Index, [string[]]$Extra = @())
    Invoke-Native {
        & $venvPy -m pip uninstall --disable-pip-version-check --yes llama_cpp_python 2>$null | Out-Null
        & $venvPy -m pip install --disable-pip-version-check --quiet --only-binary :all: "llama-cpp-python==$llamaVersion" @Extra --extra-index-url "$wheelIndex/$Index" | Out-Host
    }
    return Get-EngineMode
}

$cudaMajor = 0
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
    $smiText = Invoke-Native { & nvidia-smi 2>$null | Out-String }
    if ($smiText -match "CUDA Version:\s*(\d+)") { $cudaMajor = [int]$Matches[1] }
}

$mode = Get-EngineMode
if ($mode -and -not ($cudaMajor -ge 13 -and $mode -eq "cpu")) {
    Write-Host "  [ok] AI engine present ($mode)"
} else {
    Write-Host "  [..] Installing the local AI engine (llama.cpp)..."
    $mode = ""
    if ($cudaMajor -ge 13) {
        Write-Host "       NVIDIA GPU detected - installing the CUDA build and runtime (~900 MB)..."
        $mode = Install-Engine "cu132" @("nvidia-cuda-runtime>=13,<14", "nvidia-cublas>=13,<14")
        if ($mode -ne "gpu") { Write-Host "       CUDA build does not run here - trying the CPU build..."; $mode = "" }
    } elseif ($cudaMajor -gt 0) {
        Write-Host "       NVIDIA driver is older than CUDA 13 - using the CPU build. Update the driver for GPU support."
    }
    if (-not $mode) { $mode = Install-Engine "cpu" }
    if (-not $mode) {
        Write-Host "  [X] No working llama-cpp-python build for $(& $py --version) on this system." -ForegroundColor Red
        Write-Host "      Try Python 3.11-3.13 (64-bit), then rerun setup." -ForegroundColor Yellow
        Read-Host "  Press Enter to exit"
        exit 1
    }
    Write-Host "  [ok] Engine installed and checked ($mode)"
}
if ($mode -eq "gpu") { New-Item -ItemType File -Path $marker -Force | Out-Null }
elseif (Test-Path $marker) { Remove-Item $marker }

# 5. offline self-test (fast, no model download)
Write-Host "  [..] Running offline sanity tests..."
$env:EMBEDDING_BACKEND = "hash-stub"
Invoke-Native { & $venvPy -m pytest desktop\tests\ -q --no-header 2>&1 } | Select-Object -Last 15
if ($LASTEXITCODE -ne 0) {
    Write-Host "  [X] Self-test failed - see output above" -ForegroundColor Red
    Read-Host "  Press Enter to exit"
    exit 1
}
Remove-Item Env:EMBEDDING_BACKEND -ErrorAction SilentlyContinue
Write-Host "  [ok] Self-tests passed"

Write-Host ""
Write-Host "  Setup complete. Starting Fortis..." -ForegroundColor Green
Write-Host "  (To download the AI model, click Model and choose one - about 2.7 GB, one time."
Write-Host "   Until then, replies are placeholders.)"
Write-Host ""
& $venvPy desktop\app.py
