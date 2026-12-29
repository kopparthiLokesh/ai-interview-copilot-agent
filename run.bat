@echo off
rem One-click run for Windows.
rem Auto-runs setup if needed, starts the server, and opens your browser.
rem Options: set PORT=8001 before running, or set NO_BROWSER=1 to skip the browser.
setlocal
cd /d "%~dp0"

if not defined HOST set "HOST=127.0.0.1"
if not defined PORT set "PORT=8000"
set "URL=http://%HOST%:%PORT%"

rem Auto-setup on first run (no venv yet, or dependencies missing)
set "NEED_SETUP="
if not exist ".venv\Scripts\python.exe" set "NEED_SETUP=1"
if not defined NEED_SETUP (
  ".venv\Scripts\python.exe" -c "import sys; v=sys.version_info; raise SystemExit(0 if v.releaselevel=='final' and (3,10)<=v[:2]<=(3,12) else 1)" >nul 2>&1 || set "NEED_SETUP=1"
)
if not defined NEED_SETUP (
  ".venv\Scripts\python.exe" -c "import uvicorn, fastapi" >nul 2>&1 || set "NEED_SETUP=1"
)
if defined NEED_SETUP (
  echo ==^> First run / fixing setup ^(stable Python 3.12/3.11/3.10^)...
  call "%~dp0setup.bat"
  if errorlevel 1 (
    echo ERROR: Setup did not finish. Fix the error above, then run run.bat again.
    pause
    exit /b 1
  )
  if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Setup did not finish. Fix the error above, then run run.bat again.
    pause
    exit /b 1
  )
)

rem Make sure .env exists even if setup was skipped
if not exist ".env" copy /y ".env.example" ".env" >nul

echo.
echo ==^> Starting AI Interview Copilot Agent at %URL%
echo     Press Ctrl+C to stop.
echo.

rem Open the browser after a short delay (unless disabled)
if not "%NO_BROWSER%"=="1" (
  start "" /b cmd /c "timeout /t 2 /nobreak >nul & start %URL%"
)

".venv\Scripts\python.exe" -m uvicorn backend.app:app --host %HOST% --port %PORT%
endlocal
