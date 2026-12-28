@echo off
setlocal

cd /d "%~dp0"

echo ========================================
echo   RailSahay2 - Windows Environment Setup
echo ========================================
echo.

echo [1/4] Checking Python...
py --version
if errorlevel 1 (
    echo.
    echo ERROR: Python was not found.
    pause
    exit /b 1
)

echo.
echo [2/4] Removing old virtual environment...
if exist "windows" (
    rmdir /s /q "windows"
)

echo.
echo [3/4] Creating virtual environment...
py -m venv windows

if errorlevel 1 (
    echo.
    echo ERROR: Failed to create virtual environment.
    pause
    exit /b 1
)

echo.
echo [4/4] Installing requirements...
windows\Scripts\python.exe -m pip install --upgrade pip
windows\Scripts\python.exe -m pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install requirements.
    pause
    exit /b 1
)

echo.
echo ========================================
echo   Setup completed successfully!
echo ========================================
echo.
echo Opening new terminal with venv activated...
timeout /t 2 /nobreak >nul

start "RailSahay2 - Windows" cmd /k "cd /d ""%~dp0"" && windows\Scripts\activate"

exit /b 0
