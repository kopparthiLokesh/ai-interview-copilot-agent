@echo off
rem One-click setup for Windows.
rem Creates .venv, installs requirements, and copies .env.example to .env (once).
rem Python: prefer stable 3.12, then 3.11, then 3.10.
rem Alpha/beta/RC builds (e.g. 3.15.0a6) are REJECTED - pip/sklearn break on them.
setlocal
cd /d "%~dp0"

echo ==^> AI Interview Copilot Agent - setup

rem 1) Find a supported STABLE Python: py -3.12 first, then 3.11, then 3.10.
rem    Never use bare "py -3" - it picks the newest install, which may be
rem    an alpha like 3.15.0a6. The python-on-PATH fallback is accepted only
rem    if it is a final (stable) 3.10-3.12 release.
set "PYTHON="
py -3.12 -c "import sys; v=sys.version_info; raise SystemExit(0 if v.releaselevel=='final' and (3,10)<=v[:2]<=(3,12) else 1)" >nul 2>&1 && set "PYTHON=py -3.12"
if not defined PYTHON py -3.11 -c "import sys; v=sys.version_info; raise SystemExit(0 if v.releaselevel=='final' and (3,10)<=v[:2]<=(3,12) else 1)" >nul 2>&1 && set "PYTHON=py -3.11"
if not defined PYTHON py -3.10 -c "import sys; v=sys.version_info; raise SystemExit(0 if v.releaselevel=='final' and (3,10)<=v[:2]<=(3,12) else 1)" >nul 2>&1 && set "PYTHON=py -3.10"
if not defined PYTHON python -c "import sys; v=sys.version_info; raise SystemExit(0 if v.releaselevel=='final' and (3,10)<=v[:2]<=(3,12) else 1)" >nul 2>&1 && set "PYTHON=python"
if not defined PYTHON (
  echo ERROR: Stable Python 3.12 / 3.11 / 3.10 not found.
  echo Python 3.15 alpha is NOT supported - pip and scikit-learn break on it.
  echo Install Python 3.12 from https://www.python.org/downloads/
  echo ^(tick "Add python.exe to PATH"^), then run setup.bat again.
  echo Check with:  py -3.12 --version
  if not "%NO_PAUSE%"=="1" pause
  exit /b 1
)
for /f "delims=" %%v in ('%PYTHON% --version') do echo     Python: %%v ^(via %PYTHON%^)

rem 2) If an old .venv was made with an unsupported Python (e.g. 3.15 alpha),
rem    delete it so it is recreated cleanly below. No manual delete needed.
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -c "import sys; v=sys.version_info; raise SystemExit(0 if v.releaselevel=='final' and (3,10)<=v[:2]<=(3,12) else 1)" >nul 2>&1
  if errorlevel 1 (
    echo WARNING: Existing .venv uses an unsupported Python ^(alpha/too new^).
    echo          Deleting .venv and recreating it with %PYTHON% ...
    rmdir /s /q ".venv"
  )
)

rem 3) Create virtual environment (skip if a good one already exists)
if not exist ".venv\Scripts\python.exe" (
  echo ==^> Creating virtual environment ^(.venv^)...
  %PYTHON% -m venv .venv
  if errorlevel 1 (
    echo ERROR: Could not create the virtual environment.
    if not "%NO_PAUSE%"=="1" pause
    exit /b 1
  )
) else (
  echo     .venv already exists, reusing it.
)
for /f "delims=" %%v in ('".venv\Scripts\python.exe" --version') do echo     .venv Python: %%v

rem 4) Install dependencies into the venv.
rem    NOTE: do NOT "pip install --upgrade pip" here - that upgrade is what
rem    broke pip on the 3.15 alpha install. The bundled pip is enough.
echo ==^> Installing dependencies...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
  echo ERROR: Dependency install failed. Check your internet connection and run setup.bat again.
  if not "%NO_PAUSE%"=="1" pause
  exit /b 1
)

rem 5) Create .env from the example (never overwrite an existing .env)
if not exist ".env" (
  copy /y ".env.example" ".env" >nul
  echo ==^> Created .env from .env.example
  echo     Optional: open .env and paste ONE free key ^(e.g. GROQ_API_KEY^).
  echo     No key is fine too - the app runs in free mock/demo mode.
) else (
  echo     .env already exists, leaving it untouched.
)

echo.
echo Setup done. Now double-click run.bat to start the app.
if not "%NO_PAUSE%"=="1" pause
endlocal
exit /b 0
