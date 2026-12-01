@echo off
REM Compila o Shipping Sweet Spot Optimizer para Windows
setlocal
cd /d "%~dp0"

set PYTHON=python
where py >nul 2>nul && set PYTHON=py -3

echo ==^> Instalando dependencias...
%PYTHON% -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

echo ==^> Executando testes...
%PYTHON% -m pytest tests/ -q
if errorlevel 1 exit /b 1

echo ==^> Gerando executavel (PyInstaller)...
%PYTHON% -m PyInstaller --noconfirm --windowed ^
    --name "ShippingOptimizer" ^
    --icon="assets\icon.png" ^
    --add-data "assets;assets" ^
    --collect-all matplotlib ^
    main.py
if errorlevel 1 exit /b 1

echo ==^> Pronto! Executavel em dist\ShippingOptimizer\ShippingOptimizer.exe
endlocal
