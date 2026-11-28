@echo off
setlocal enabledelayedexpansion

title N.O.I.R. — Neural Orchestration, Intelligence ^& Response
echo =======================================================================
echo   N.O.I.R. — Autonomous Hybrid Multi-Agent AI Ecosystem
echo   Visual Identity: Obsidian Aura ^| Voice: N.O.I.R. Obsidian Voice
echo   Zero Paid AI APIs ^| First-Party Permanent API Owned ^& Controlled
echo =======================================================================
echo.

:: 1. Check Python installation
where python >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Python 3.11+ is not found in PATH.
    echo Please install Python 3.11 or later from https://www.python.org/
    pause
    exit /b 1
)

:: 2. Check virtual environment
if not exist ".venv\Scripts\python.exe" (
    echo [*] Creating isolated virtual environment in .venv...
    python -m venv .venv
    echo [*] Installing N.O.I.R. core dependencies...
    .\.venv\Scripts\python.exe -m pip install --upgrade pip
    .\.venv\Scripts\pip.exe install -e .
)

:: 3. Run diagnostics
echo [*] Running N.O.I.R. Doctor diagnostics...
.\.venv\Scripts\python.exe -m noir.core.cli doctor

:: 4. Launch First-Party Permanent API in background & CLI
echo.
echo =======================================================================
echo   Launching N.O.I.R. Sovereign Gateway on http://127.0.0.1:8000
echo   To launch Desktop GUI: cd apps\desktop ^&^& npm run tauri dev
echo   To launch Interactive REPL: noir chat
echo =======================================================================
echo.

.\.venv\Scripts\python.exe -m noir.core.cli serve --host 127.0.0.1 --port 8000
pause
