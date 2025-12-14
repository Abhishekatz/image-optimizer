#!/bin/bash
# Quick Test Script for ImageOptimizer
# Run this to generate test images and launch the app

echo "🎨 ImageOptimizer - Quick Start Script"
echo "======================================"
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Create one with: python -m venv venv"
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/Scripts/activate 2>/dev/null || source venv/bin/activate

# Install dependencies if needed
echo "📥 Checking dependencies..."
pip install -q -r requirements.txt

# Generate test images
echo ""
echo "🎨 Generating test images..."
python generate_test_images.py

echo ""
echo "🚀 Launching Streamlit app..."
echo "   App will open in your browser automatically"
echo "   Use test images from 'test_images/' folder"
echo ""
echo "Press Ctrl+C to stop the app"
echo ""

# Run the app
streamlit run app.py
