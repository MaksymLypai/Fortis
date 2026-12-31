#!/usr/bin/env bash
# Fortis Desktop setup (macOS / Linux)
# Usage:  bash setup.sh
set -euo pipefail

echo ""
echo "  Fortis - Cybersecurity Advisor : setup"
echo "  ----------------------------------------"

# 1. Python check. matplotlib 3.11.2 needs Python 3.11 or newer.
supported() { "$1" -c 'import sys; sys.exit(sys.version_info < (3, 11))' >/dev/null 2>&1; }
PY=""
for c in python3 python3.14 python3.13 python3.12 python3.11 python; do
    if supported "$c"; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
    echo "  [X] Python 3.11 or newer not found. Install it (https://www.python.org/downloads/)"
    echo "      or via brew: brew install python"
    exit 1
fi
echo "  [ok] $("$PY" --version)"

# 2. venv
cd "$(dirname "$0")"
#    Checks for pip, not only python: a failed attempt leaves a .venv without pip.
if ! supported .venv/bin/python || ! .venv/bin/python -m pip --version >/dev/null 2>&1; then
    echo "  [..] Creating virtual environment (one-time)..."
    "$PY" -m venv --clear .venv >/dev/null 2>&1 || {
        echo "  [X] Python could not create a virtual environment."
        echo "      On Debian or Ubuntu, run: sudo apt install python3-venv"
        echo "      Then run this script again."
        exit 1
    }
fi
echo "  [ok] Virtual environment ready"
VPY=".venv/bin/python"

# 3. dependencies
if ! "$VPY" -c "import fastapi, chromadb, fitz, docx, pptx, openpyxl, reportlab, huggingface_hub, uvicorn, multipart, rank_bm25, matplotlib, webview, pytest" >/dev/null 2>&1; then
    echo "  [..] Installing dependencies (first run only, ~5 min)..."
    "$VPY" -m pip install --disable-pip-version-check -r requirements-dev.txt || {
        echo "  [X] Dependency install failed - check internet connection"
        exit 1
    }
    echo "  [ok] Dependencies installed"
else
    echo "  [ok] Dependencies present"
fi

# 4. llama-cpp-python
#    Prebuilt wheels only. The version is pinned because newer prebuilt wheels
#    crashed on CPUs without AVX-512; engine.runtime_check confirms the build
#    really runs, not just imports.
LLAMA_VERSION="0.3.36"
WHEELS="https://abetlen.github.io/llama-cpp-python/whl"
MARKER=".llama-cuda-ok"
engine_mode() { "$VPY" -m engine.runtime_check 2>/dev/null || true; }
install_engine() {
    "$VPY" -m pip uninstall --disable-pip-version-check --yes llama_cpp_python >/dev/null 2>&1 || true
    "$VPY" -m pip install --disable-pip-version-check --quiet --only-binary :all: \
        "llama-cpp-python==$LLAMA_VERSION" --extra-index-url "$WHEELS/$1" >&2 || true
    engine_mode
}
MODE="$(engine_mode)"
if [ -z "$MODE" ]; then
    echo "  [..] Installing the local AI engine (llama.cpp)..."
    if command -v nvidia-smi >/dev/null 2>&1 && nvidia-smi -L >/dev/null 2>&1; then
        echo "       NVIDIA GPU detected - trying the CUDA wheel first..."
        MODE="$(install_engine cu124)"
        [ "$MODE" = "gpu" ] || MODE=""
    fi
    [ -n "$MODE" ] || MODE="$(install_engine cpu)"
    if [ -z "$MODE" ]; then
        echo "  [X] No working llama-cpp-python build for this system."
        echo "      Check $WHEELS/ for available wheels."
        exit 1
    fi
fi
echo "  [ok] AI engine ready ($MODE)"
if [ "$MODE" = "gpu" ]; then touch "$MARKER"; else rm -f "$MARKER"; fi

# 5. offline self-test
echo "  [..] Running offline sanity tests..."
EMBEDDING_BACKEND=hash-stub "$VPY" -m pytest desktop/tests/ -q --no-header | tail -n 15 || {
    echo "  [X] Self-test failed - see output above"
    exit 1
}
echo "  [ok] Self-tests passed"

echo ""
echo "  Setup complete. Starting Fortis..."
echo "  (To download the AI model, click Model and choose one - about 2.7 GB, one time."
echo "   Until then, replies are placeholders.)"
echo ""
exec "$VPY" desktop/app.py
