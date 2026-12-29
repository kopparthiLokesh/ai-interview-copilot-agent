#!/usr/bin/env bash
# FULL AUTOMATION - okka script, antha jaruguthundi (Mac / Linux).
# Setup -> Tests -> Demo -> ML train -> ETL -> MCP check -> Web app + browser.
# Options:  NO_BROWSER=1 ./run_all.sh   (browser open cheyadu)
#           SKIP_WEB=1  ./run_all.sh   (web start cheyakunda check matrame)
#           PORT=8001   ./run_all.sh   (vere port)
set -uo pipefail
cd "$(dirname "$0")"

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"
URL="http://${HOST}:${PORT}"
FAILED=""

step() { echo ""; echo "=================================================="; echo "==> $1"; echo "=================================================="; }
run_step() {  # run_step "Name" command...
  local name="$1"; shift
  step "$name"
  if "$@"; then
    echo "--- OK: $name"
  else
    echo "--- PROBLEM: $name (paina error chudu)"
    FAILED="${FAILED} ${name};"
  fi
}

echo "AI Interview Copilot - FULL PROCESS START"

# 1) Setup (venv lekapothe / deps lekapothe matrame install chestundi)
step "1/7 Setup"
if [ ! -x ".venv/bin/python" ] || ! .venv/bin/python -c "import uvicorn, fastapi, sklearn" >/dev/null 2>&1; then
  if ./setup.sh; then echo "--- OK: Setup"; else echo "--- PROBLEM: Setup"; FAILED="${FAILED} Setup;"; fi
else
  echo "Setup already done (.venv ready), skip chestunna."
  echo "--- OK: Setup"
fi
[ -f ".env" ] || cp .env.example .env
PY=".venv/bin/python"
[ -x "$PY" ] || PY="python3"

# 2) Tests  3) Demo  4) ML train  5) ETL  6) MCP check
run_step "2/7 Tests"     "$PY" -m unittest discover -s tests -v
run_step "3/7 Demo"      "$PY" run_demo.py
run_step "4/7 ML train"  "$PY" -m backend.ml_model
run_step "5/7 ETL"       "$PY" -m data_engineering.etl
run_step "6/7 MCP check" "$PY" check_mcp.py

echo ""
if [ -n "$FAILED" ]; then
  echo "WARNING: ee steps lo problem vachindi:${FAILED}"
  echo "Web app aina start chestunna, paina errors chusi fix chey."
else
  echo "ALL CHECKS PASS. Super bro!"
fi

# 7) Web app + browser
if [ "${SKIP_WEB:-0}" = "1" ]; then
  echo "SKIP_WEB=1 kabatti web start cheyatledu. Antha done."
  [ -z "$FAILED" ] && exit 0 || exit 1
fi
step "7/7 Web app start: $URL  (stop cheyadaniki Ctrl+C)"
if [ "${NO_BROWSER:-0}" != "1" ]; then
  (
    sleep 2
    if command -v open >/dev/null 2>&1; then open "$URL" >/dev/null 2>&1 || true
    elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$URL" >/dev/null 2>&1 || true
    fi
  ) &
fi
exec "$PY" -m uvicorn backend.app:app --host "$HOST" --port "$PORT"
