@echo off
setlocal enabledelayedexpansion
title N.O.I.R. Interactive Terminal REPL

cd /d "%~dp0"
echo =======================================================================
echo   Starting N.O.I.R. Interactive Cognitive Chat REPL...
echo   Type 'exit', 'quit', or ':q' to leave the session.
echo =======================================================================
echo.

.\.venv\Scripts\noir.exe chat
pause
