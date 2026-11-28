@echo off
setlocal enabledelayedexpansion
title N.O.I.R. Desktop Application (Obsidian Aura)

echo =======================================================================
echo   N.O.I.R. — Standalone Desktop Application
echo   Visual Identity: Obsidian Aura | Voice: N.O.I.R. Obsidian Voice
echo =======================================================================
echo.

cd /d "%~dp0"

:: 1. Ensure backend is running
netstat -ano | findstr ":8000" | findstr "LISTENING" >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [*] Starting N.O.I.R. Sovereign Gateway in background...
    start /min "NOIR_Gateway" .\.venv\Scripts\python.exe -m noir.core.cli serve --host 127.0.0.1 --port 8000
    timeout /t 2 /nobreak >nul
) else (
    echo [✓] N.O.I.R. Gateway is already active on http://127.0.0.1:8000
)

:: 2. Launch Standalone Native Window via Windows Edge/WebView2 App Mode
echo [*] Launching N.O.I.R. Desktop Window...
where msedge >nul 2>nul
if %ERRORLEVEL% equ 0 (
    start "" msedge.exe --app="http://127.0.0.1:8000" --window-size=1280,820
) else (
    start http://127.0.0.1:8000
)

echo [✓] N.O.I.R. Desktop Application launched successfully.
timeout /t 3 /nobreak >nul
exit /b 0
