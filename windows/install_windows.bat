@echo off
cd /d "%~dp0.."

echo == Text Expander - instalacao Windows ==

set "PYTHON_CMD="

where py >nul 2>nul
if not errorlevel 1 (
    set "PYTHON_CMD=py"
    goto :python_found
)

where python >nul 2>nul
if not errorlevel 1 (
    set "PYTHON_CMD=python"
    goto :python_found
)

echo.
echo Python nao encontrado.
echo Teste:
echo   py --version
echo   python --version
pause
exit /b 1

:python_found
echo Python encontrado:
%PYTHON_CMD% --version

echo.
echo Criando/atualizando ambiente virtual...
%PYTHON_CMD% -m venv .venv

if errorlevel 1 (
    echo ERRO ao criar ambiente virtual.
    pause
    exit /b 1
)

echo.
echo Atualizando pip...
".venv\Scripts\python.exe" -m pip install --upgrade pip

echo.
echo Instalando/atualizando dependencias...
".venv\Scripts\python.exe" -m pip install --upgrade -r requirements.txt

if errorlevel 1 (
    echo ERRO ao instalar dependencias.
    pause
    exit /b 1
)

echo.
echo Versoes instaladas:
".venv\Scripts\python.exe" --version
".venv\Scripts\python.exe" -c "import importlib.metadata; print('pynput', importlib.metadata.version('pynput')); print('pyperclip', importlib.metadata.version('pyperclip'))"

echo.
echo ========================================
echo Instalacao/atualizacao concluida.
echo ========================================
echo.
echo Primeiro execute:
echo   windows\diagnostico_windows.bat
echo.
echo Se o diagnostico mostrar as teclas, execute:
echo   windows\start_windows.bat
echo.
pause
