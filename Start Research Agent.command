#!/bin/bash
# Life Science Research Agent - Double-click to start!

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
    echo "Please install Python 3 from https://www.python.org/downloads/"
    echo ""
    read -p "Press Enter to close..."
    exit 1
fi

echo "🔍 Checking dependencies..."

# Install dependencies if needed
pip3 install -q flask flask-cors openai requests reportlab python-dotenv 2>/dev/null

echo "✅ Dependencies ready"
echo ""
echo "🚀 Starting server..."
echo "📍 Opening browser at http://localhost:5000"
echo ""
echo "💡 To stop the server, close this window or press Ctrl+C"
echo ""
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Wait a moment then open browser
(sleep 2 && open "http://localhost:5000") &

# Run the application
python3 -c "
import sys
sys.path.insert(0, '.')
from app import app
app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
"
