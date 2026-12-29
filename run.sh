#!/usr/bin/env bash
# One-click run for macOS / Linux.
# Auto-runs setup if needed, starts the server, and opens your browser.
# Options: PORT=8001 ./run.sh   |   NO_BROWSER=1 ./run.sh
set -euo pipefail
cd "$(dirname "$0")"

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"
URL="http://${HOST}:${PORT}"

# Auto-setup on first run (no venv yet, or dependencies missing)
if [ ! -x ".venv/bin/python" ] || ! .venv/bin/python -c "import uvicorn, fastapi" >/dev/null 2>&1; then
  echo "==> First run: doing one-time setup..."
  ./setup.sh
fi

# Make sure .env exists even if setup was skipped
[ -f ".env" ] || cp .env.example .env

echo ""
echo "==> Starting AI Interview Copilot Agent at ${URL}"
echo "    Press Ctrl+C to stop."
echo ""

# Open the browser after a short delay, in the background (unless disabled)
if [ "${NO_BROWSER:-0}" != "1" ]; then
  (
    sleep 2
    if command -v open >/dev/null 2>&1; then
      open "$URL" >/dev/null 2>&1 || true          # macOS
    elif command -v xdg-open >/dev/null 2>&1; then
      xdg-open "$URL" >/dev/null 2>&1 || true      # Linux
    fi
  ) &
fi

exec .venv/bin/python -m uvicorn backend.app:app --host "$HOST" --port "$PORT"
