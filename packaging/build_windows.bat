@echo off
rem Build AQ6375Monitor.exe (single-file, windowed) with PyInstaller.
rem Requirements: Python 3.11 x64 with requirements-dev.txt installed.
setlocal
cd /d "%~dp0\.."
echo [1/2] Installing/checking build requirements ...
python -m pip install -r requirements-dev.txt --trusted-host pypi.org --trusted-host files.pythonhosted.org
if errorlevel 1 ( echo pip install failed & exit /b 1 )
echo [2/2] Building exe ...
python -m PyInstaller packaging\AQ6375Monitor.spec --noconfirm --clean
if errorlevel 1 ( echo Build failed & exit /b 1 )
echo.
echo Done: %CD%\dist\AQ6375Monitor.exe
endlocal
