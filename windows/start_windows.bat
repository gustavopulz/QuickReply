@echo off
cd /d "%~dp0.."

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" app.py
    goto :eof
)

where py >nul 2>nul
if not errorlevel 1 (
    py app.py
    goto :eof
)

where python >nul 2>nul
if not errorlevel 1 (
    python app.py
    goto :eof
)

echo Python nao encontrado.
pause
