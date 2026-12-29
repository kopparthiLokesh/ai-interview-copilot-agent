@echo off
rem GitHub ki push cheyadaniki okka script (Windows). Double-click chey.
rem Mundu GitHub lo EMPTY repo create chey (README tick cheyaku).
rem Script repo URL aduguthundi, init/add/commit/push antha chestundi.
rem Password/token script lo save cheyadu - login Git/browser aduguthundi.
rem Test kosam: set PUSH_DRY_RUN=1 mundu pettu (push cheyadu).
setlocal EnableDelayedExpansion
cd /d "%~dp0"

git --version >nul 2>&1 || (
  echo ERROR: Git ledu. Install chey: https://git-scm.com/downloads
  pause & exit /b 1
)

set "REPO_URL=%~1"
if not defined REPO_URL (
  echo GitHub lo empty repo create chesava? ^(README add cheyaku^)
  echo Example URL: https://github.com/kopparthiLokesh/ai-interview-copilot-agent.git
  set /p "REPO_URL=Repo URL paste chey: "
)
rem Safety: URL lo token/password vunte reject
echo !REPO_URL! | findstr /r /c:"https://[^/]*@github.com" >nul && (
  echo ERROR: URL lo token/password vundi, adi vadaku. Normal URL ivvu.
  pause & exit /b 1
)
echo !REPO_URL! | findstr /b /c:"https://github.com/" /c:"git@github.com:" >nul || (
  echo ERROR: GitHub URL laga ledu: !REPO_URL!
  pause & exit /b 1
)
if /i not "!REPO_URL:~-4!"==".git" set "REPO_URL=!REPO_URL!.git"

rem .env / .venv eppudu push avvakudadu
if not exist ".gitignore" type nul > ".gitignore"
for %%P in (".env" ".venv/" "__pycache__/" "*.pyc" "data_engineering/warehouse.db") do (
  findstr /x /c:"%%~P" ".gitignore" >nul || echo %%~P>>".gitignore"
)

rem Init (already repo vunte skip)
if not exist ".git" (
  git init -b main 2>nul || ( git init && git branch -M main )
)

rem Commit kosam name/email lekapothe adugu (password kadu)
for /f "delims=" %%n in ('git config user.name 2^>nul') do set "GIT_NAME=%%n"
if not defined GIT_NAME (
  set /p "GIT_NAME=Git name (example: Kopparthi Lokesh): "
  git config user.name "!GIT_NAME!"
)
for /f "delims=" %%e in ('git config user.email 2^>nul') do set "GIT_EMAIL=%%e"
if not defined GIT_EMAIL (
  set /p "GIT_EMAIL=Git email (GitHub email): "
  git config user.email "!GIT_EMAIL!"
)

git add -A
rem Double safety: .env stage ayithe aapey
git diff --cached --name-only | findstr /x /c:".env" >nul && (
  echo ERROR: .env stage ayindi, push aapestunna. .gitignore check chey.
  git reset -q -- .env
  pause & exit /b 1
)
git diff --cached --quiet
if errorlevel 1 (
  set "MSG=%~2"
  if not defined MSG set "MSG=AI Interview Copilot Agent: multi-agent, MCP, ML/DL, ETL, DSA"
  git commit -m "!MSG!"
) else (
  echo Commit cheyadaniki kotha changes levu.
)

git remote get-url origin >nul 2>&1
if errorlevel 1 ( git remote add origin "!REPO_URL!" ) else ( git remote set-url origin "!REPO_URL!" )

if "%PUSH_DRY_RUN%"=="1" (
  echo DRY RUN: push cheyaledu. Ready command: git push -u origin main -^> !REPO_URL!
  pause & exit /b 0
)
echo Push chestunna... login adigithe browser/Git lo login chey ^(script password save cheyadu^).
git push -u origin main || (
  echo.
  echo Push fail ayindi. Common reasons:
  echo 1^) Repo GitHub lo create cheyaledu / URL tappu
  echo 2^) Repo empty kadu ^(README vundi^) - kotha empty repo create chey
  echo 3^) Login cancel chesav - malli push_github.bat double-click chey
  pause & exit /b 1
)
echo.
echo DONE bro! Repo: !REPO_URL!
echo Resume lo ee link pettu ^(.git teesey^): !REPO_URL!
pause
endlocal
