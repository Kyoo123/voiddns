#!/bin/bash
# VoidDNS Setup Script for Linux/Mac

echo "===================================="
echo "VoidDNS - Setup Script"
echo "===================================="
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "Python detected:"
python3 --version
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to create virtual environment"
    exit 1
fi
echo "Virtual environment created successfully."
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo ""

# Make run script executable
chmod +x run.sh

echo "===================================="
echo "Setup completed successfully!"
echo "===================================="
echo ""
echo "To start the application:"
echo "  1. Run: ./run.sh"
echo "  2. Open browser: http://localhost:8000"
echo ""
