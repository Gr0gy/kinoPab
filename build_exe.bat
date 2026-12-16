@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"

"%PY%" -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --add-data "resources/images;resources/images" ^
  --add-data "resources/icons;resources/icons" ^
  --add-data ".env;." ^
  --name "kinoPab" ^
  --icon="resources/icons/kinoPab.ico" ^
  main.py

if errorlevel 1 (
    echo.
    echo Build failed.
    pause
    exit /b 1
)

echo.
echo Done: dist\kinoPab.exe
pause
