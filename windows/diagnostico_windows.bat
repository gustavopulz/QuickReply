@echo off
cd /d "%~dp0.."

if not exist ".venv\Scripts\python.exe" (
    echo Ambiente virtual nao encontrado.
    echo Execute windows\install_windows.bat primeiro.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" diagnostico_teclado.py

echo.
pause
