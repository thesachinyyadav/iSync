@echo off
color 0A
echo.
echo ================================================
echo   📱 PhotosGitControl - iPhone Sync Manager
echo   Smart sync with AI assistance
echo ================================================
echo.

echo 🔍 Checking Python...
python --version 2>nul
if errorlevel 1 (
    echo ❌ Python not found! Install Python 3.7+ from python.org
    pause
    exit /b 1
)

echo 📦 Checking dependencies...
pip show requests >nul 2>&1
if errorlevel 1 (
    echo 🔄 Installing requests...
    pip install requests
)

echo ✅ All ready!
echo.
echo 🚀 Starting PhotosGitControl...
echo 📱 Connect your iPhone backup drive (E:/iPhone)
echo 💾 Files will sync to organized date folders (D:/iPhone/YYYY-MM-DD/)
echo.
python "D:\bca\warp projects\PhotosGitcontrol\PhotosGitControl.py"

if errorlevel 1 (
    echo.
    echo ❌ Error occurred
    pause
)
