@echo off
REM Quick Test Script for ImageOptimizer (Windows)
REM Run this to generate test images and launch the app

echo 🎨 ImageOptimizer - Quick Start Script
echo ======================================
echo.

REM Check if venv exists
if not exist "venv\" (
    echo ❌ Virtual environment not found!
    echo Create one with: python -m venv venv
    pause
    exit /b 1
)

REM Activate virtual environment
echo 📦 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies if needed
echo 📥 Checking dependencies...
pip install -q -r requirements.txt

REM Generate test images
echo.
echo 🎨 Generating test images...
python generate_test_images.py

echo.
echo 🚀 Launching Streamlit app...
echo    App will open in your browser automatically
echo    Use test images from 'test_images\' folder
echo.
echo Press Ctrl+C to stop the app
echo.

REM Run the app
streamlit run app.py
