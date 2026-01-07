#!/bin/bash
# Life Science Research Agent - Double-click to start (Linux)

# Get the directory where this script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

# Clear screen and show welcome
clear
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                                                               ║"
echo "║   🧬 Life Science Research Agent                              ║"
echo "║   AI-Powered Scientific Research & Hypothesis Generation      ║"
echo "║                                                               ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed!"
    echo "Please install Python 3:"
    echo "  Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "  Fedora: sudo dnf install python3 python3-pip"
    echo ""
    read -p "Press Enter to close..."
    exit 1
fi

echo "🔍 Checking dependencies..."

# Install dependencies if needed
pip3 install -q flask flask-cors openai requests reportlab python-dotenv 2>/dev/null || \
python3 -m pip install -q flask flask-cors openai requests reportlab python-dotenv 2>/dev/null

echo "✅ Dependencies ready"
echo ""
echo "🚀 Starting server..."
echo "📍 Opening browser at http://localhost:5000"
echo ""
echo "💡 To stop the server, close this window or press Ctrl+C"
echo ""
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Open browser after delay (cross-platform for Linux)
(sleep 2 && xdg-open "http://localhost:5000" 2>/dev/null || sensible-browser "http://localhost:5000" 2>/dev/null || firefox "http://localhost:5000" 2>/dev/null || google-chrome "http://localhost:5000" 2>/dev/null) &

# Run the application
python3 run.py
