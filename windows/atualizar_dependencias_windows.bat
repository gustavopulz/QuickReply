@echo off
cd /d "%~dp0.."

if not exist ".venv\Scripts\python.exe" (
    echo Ambiente virtual nao encontrado.
    echo Execute windows\install_windows.bat primeiro.
    pause
    exit /b 1
)

echo Atualizando dependencias...
".venv\Scripts\python.exe" -m pip install --upgrade -r requirements.txt

echo.
".venv\Scripts\python.exe" -c "import importlib.metadata; print('pynput', importlib.metadata.version('pynput')); print('pyperclip', importlib.metadata.version('pyperclip'))"

echo.
pause
