#!/bin/bash
# VoidDNS Startup Script for Linux/Mac

echo "Starting VoidDNS Scanner..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Start the application
echo "Starting server on http://localhost:8000"
echo "Press Ctrl+C to stop the server"
echo ""
python main.py
