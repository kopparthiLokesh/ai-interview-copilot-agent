#!/usr/bin/env bash
# GitHub ki push cheyadaniki okka script (Mac / Linux).
# Mundu GitHub lo EMPTY repo create chey (README tick cheyaku),
# tarvata:  ./push_github.sh
# Script repo URL aduguthundi, init/add/commit/push antha chestundi.
# Password/token script lo save cheyadu - login Git/browser aduguthundi.
# Test kosam: PUSH_DRY_RUN=1 ./push_github.sh <url>  (push cheyadu)
set -uo pipefail
cd "$(dirname "$0")"

command -v git >/dev/null 2>&1 || { echo "ERROR: Git ledu. Install chey: https://git-scm.com/downloads"; exit 1; }

REPO_URL="${1:-}"
if [ -z "$REPO_URL" ]; then
  echo "GitHub lo empty repo create chesava? (README add cheyaku)"
  echo "Example URL: https://github.com/kopparthiLokesh/ai-interview-copilot-agent.git"
  read -r -p "Repo URL paste chey: " REPO_URL
fi
# Safety: URL lo token/password vunte reject (credentials store cheyam)
case "$REPO_URL" in
  https://*@github.com/*) echo "ERROR: URL lo token/password vundi, adi vadaku. Normal URL ivvu: https://github.com/USER/REPO.git"; exit 1 ;;
  https://github.com/*/*.git|https://github.com/*/*|git@github.com:*/*.git|git@github.com:*/*) ;;
  *) echo "ERROR: GitHub URL laga ledu: $REPO_URL"; exit 1 ;;
esac
case "$REPO_URL" in *.git) ;; *) REPO_URL="${REPO_URL}.git" ;; esac

# .env / .venv eppudu push avvakudadu
touch .gitignore
for pat in ".env" ".venv/" "__pycache__/" "*.pyc" "data_engineering/warehouse.db"; do
  grep -qxF "$pat" .gitignore || echo "$pat" >> .gitignore
done

# Init (already repo vunte skip)
if [ ! -d ".git" ]; then
  git init -b main 2>/dev/null || { git init && git checkout -b main 2>/dev/null || git branch -M main; }
fi
git symbolic-ref --short HEAD >/dev/null 2>&1 || git checkout -b main

# Commit kosam name/email lekapothe adugu (ee repo ki matrame, password kadu)
if [ -z "$(git config user.name || true)" ]; then
  read -r -p "Git name (example: Kopparthi Lokesh): " GIT_NAME
  git config user.name "$GIT_NAME"
fi
if [ -z "$(git config user.email || true)" ]; then
  read -r -p "Git email (GitHub email): " GIT_EMAIL
  git config user.email "$GIT_EMAIL"
fi

git add -A
# Double safety: .env stage ayithe aapey
if git diff --cached --name-only | grep -qx ".env"; then
  echo "ERROR: .env stage ayindi, push aapestunna. .gitignore check chey."
  git reset -q -- .env
  exit 1
fi
if git diff --cached --quiet; then
  echo "Commit cheyadaniki kotha changes levu."
else
  git commit -m "${2:-AI Interview Copilot Agent: multi-agent, MCP, ML/DL, ETL, DSA}"
fi

if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REPO_URL"
else
  git remote add origin "$REPO_URL"
fi

if [ "${PUSH_DRY_RUN:-0}" = "1" ]; then
  echo "DRY RUN: push cheyaledu. Ready command: git push -u origin main  ->  $REPO_URL"
  exit 0
fi
echo "Push chestunna... login adigithe browser/Git lo login chey (script password save cheyadu)."
git push -u origin main || {
  echo ""
  echo "Push fail ayindi. Common reasons:"
  echo "1) Repo GitHub lo create cheyaledu / URL tappu"
  echo "2) Repo empty kadu (README vundi) - kotha empty repo create chey"
  echo "3) Login cancel chesav - malli ./push_github.sh run chey"
  exit 1
}
echo ""
echo "DONE bro! Repo: ${REPO_URL%.git}"
echo "Resume lo ee link pettu: ${REPO_URL%.git}"
