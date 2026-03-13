@echo off
chcp 65001 >nul
echo 🚀 Core_Link Local Testing - Quick Start
echo =========================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo ❌ Virtual environment not found!
    echo Run: python -m venv venv
    pause
    exit /b 1
)

REM Check if Node.js is installed
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Node.js not found! Please install Node.js 18+
    echo Download from: https://nodejs.org/
    pause
    exit /b 1
)

REM Activate virtual environment and start Django
echo 🔧 Starting Django Backend...
start "Django Backend" cmd /k "venv\Scripts\activate.bat && python manage.py runserver"

REM Wait a moment for Django to start
timeout /t 3 /nobreak >nul

REM Check if Django is running
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://127.0.0.1:8000' -TimeoutSec 5; Write-Host '✅ Django is running!' } catch { Write-Host '⚠️  Django starting...' }"

echo.
echo ⚛️  Starting Next.js Frontend...
cd frontend

REM Check if node_modules exists
if not exist "node_modules" (
    echo 📦 Installing dependencies...
    call npm install
    if %ERRORLEVEL% NEQ 0 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Start Next.js
start "Next.js Frontend" cmd /k "npm run dev"

echo.
echo =========================================
echo ✅ Both servers starting!
echo.
echo Django:   http://127.0.0.1:8000
echo Next.js:  http://localhost:3000
echo.
echo Testing URLs:
echo - API Docs:   http://127.0.0.1:8000/api/
echo - Admin:      http://127.0.0.1:8000/admin/
echo - Frontend:   http://localhost:3000
echo.
echo Press any key to open browsers...
pause >nul

REM Open browsers
start http://localhost:3000
start http://127.0.0.1:8000/admin/

echo.
echo 🎉 Happy Testing!
echo.
echo To stop:
echo - Close the Django terminal window
echo - Close the Next.js terminal window
echo.
pause
