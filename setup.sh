#!/usr/bin/env bash
# One-click setup for macOS / Linux.
# Creates .venv, installs requirements, and copies .env.example -> .env (once).
set -euo pipefail
cd "$(dirname "$0")"

echo "==> AI Interview Copilot Agent - setup"

# 1) Find Python 3.10+
PYTHON=""
for cmd in python3 python; do
  if command -v "$cmd" >/dev/null 2>&1; then
    if "$cmd" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)'; then
      PYTHON="$cmd"
      break
    fi
  fi
done
if [ -z "$PYTHON" ]; then
  echo "ERROR: Python 3.10+ not found. Install it from https://www.python.org/downloads/ and run this again."
  exit 1
fi
echo "    Python: $($PYTHON --version)"

# 2) Create virtual environment (skip if it already exists)
if [ ! -x ".venv/bin/python" ]; then
  echo "==> Creating virtual environment (.venv)..."
  "$PYTHON" -m venv .venv
else
  echo "    .venv already exists, reusing it."
fi

# 3) Install dependencies into the venv
echo "==> Installing dependencies..."
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

# 4) Create .env from the example (never overwrite an existing .env)
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "==> Created .env from .env.example"
  echo "    Optional: open .env and paste ONE free key (e.g. GROQ_API_KEY)."
  echo "    No key is fine too - the app runs in free mock/demo mode."
else
  echo "    .env already exists, leaving it untouched."
fi

echo ""
echo "Setup done. Now start the app with:"
echo "    ./run.sh"
