@echo off
rem FULL AUTOMATION - okka script, antha jaruguthundi (Windows).
rem Setup -> Tests -> Demo -> ML train -> ETL -> MCP check -> Web app + browser.
rem Just double-click this file. Options: set NO_BROWSER=1 / SKIP_WEB=1 / PORT=8001
setlocal EnableDelayedExpansion
cd /d "%~dp0"
if not defined HOST set "HOST=127.0.0.1"
if not defined PORT set "PORT=8000"
set "URL=http://%HOST%:%PORT%"
set "FAILED="

echo AI Interview Copilot - FULL PROCESS START

rem 1) Setup (venv lekapothe / deps lekapothe matrame install chestundi)
echo.
echo ==================================================
echo ==^> 1/7 Setup
echo ==================================================
rem Setup kavali ante: .venv lekapothe, .venv unsupported Python tho
rem create ayithe (e.g. 3.15 alpha - setup.bat danini delete chesi
rem stable 3.12/3.11/3.10 tho recreate chestundi), leda deps lekapothe.
set "NEED_SETUP="
if not exist ".venv\Scripts\python.exe" set "NEED_SETUP=1"
if not defined NEED_SETUP (
  ".venv\Scripts\python.exe" -c "import sys; v=sys.version_info; raise SystemExit(0 if v.releaselevel=='final' and (3,10)<=v[:2]<=(3,12) else 1)" >nul 2>&1 || set "NEED_SETUP=1"
)
if not defined NEED_SETUP (
  ".venv\Scripts\python.exe" -c "import uvicorn, fastapi, sklearn" >nul 2>&1 || set "NEED_SETUP=1"
)
if defined NEED_SETUP (
  set "NO_PAUSE=1"
  call "%~dp0setup.bat"
  if errorlevel 1 (
    echo ERROR: Setup fail ayindi. Paina error chusi malli run_all.bat double-click chey.
    pause
    exit /b 1
  )
  if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Setup fail ayindi. Paina error chusi malli run_all.bat double-click chey.
    pause
    exit /b 1
  )
) else (
  echo Setup already done ^(.venv ready^), skip chestunna.
)
if not exist ".env" copy /y ".env.example" ".env" >nul
set "PY=.venv\Scripts\python.exe"
echo --- OK: Setup

rem 2) Tests
call :run_step "2/7 Tests" "%PY%" -m unittest discover -s tests -v
rem 3) Demo
call :run_step "3/7 Demo" "%PY%" run_demo.py
rem 4) ML train
call :run_step "4/7 ML train" "%PY%" -m backend.ml_model
rem 5) ETL
call :run_step "5/7 ETL" "%PY%" -m data_engineering.etl
rem 6) MCP check
call :run_step "6/7 MCP check" "%PY%" check_mcp.py

echo.
if defined FAILED (
  echo WARNING: ee steps lo problem vachindi:!FAILED!
  echo Web app aina start chestunna, paina errors chusi fix chey.
) else (
  echo ALL CHECKS PASS. Super bro!
)

rem 7) Web app + browser
if "%SKIP_WEB%"=="1" (
  echo SKIP_WEB=1 kabatti web start cheyatledu. Antha done.
  if defined FAILED ( pause & exit /b 1 ) else ( pause & exit /b 0 )
)
echo.
echo ==================================================
echo ==^> 7/7 Web app start: %URL%  ^(stop cheyadaniki Ctrl+C^)
echo ==================================================
if not "%NO_BROWSER%"=="1" (
  start "" /b cmd /c "timeout /t 2 /nobreak >nul & start %URL%"
)
"%PY%" -m uvicorn backend.app:app --host %HOST% --port %PORT%
endlocal
exit /b 0

:run_step
echo.
echo ==================================================
echo ==^> %~1
echo ==================================================
set "STEP_NAME=%~1"
shift
%1 %2 %3 %4 %5 %6 %7 %8 %9
if errorlevel 1 (
  echo --- PROBLEM: !STEP_NAME! ^(paina error chudu^)
  set "FAILED=!FAILED! !STEP_NAME!;"
) else (
  echo --- OK: !STEP_NAME!
)
exit /b 0
