#!/usr/bin/env python3
"""
Life Science Research Agent System - Main Entry Point
Run this script to start the web application
"""
import os
import sys
import webbrowser
from threading import Timer

def check_dependencies():
    """Check if required dependencies are installed"""
    required = ['flask', 'flask_cors', 'openai', 'requests', 'reportlab']
    missing = []
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print("❌ Missing required packages:", ", ".join(missing))
        print("\nPlease install them by running:")
        print("  pip install -r requirements.txt")
        sys.exit(1)

def open_browser():
    """Open browser after server starts"""
    webbrowser.open('http://localhost:5000')

def main():
    """Main entry point"""
    print("""
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   🧬 Life Science Research Agent System                       ║
║   AI-Powered Scientific Research & Hypothesis Generation      ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
    """)
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    check_dependencies()
    print("✅ All dependencies installed\n")
    
    # Create necessary directories
    os.makedirs("templates", exist_ok=True)
    os.makedirs("static", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    
    # Import app after dependency check
    from app import app
    
    print("🚀 Starting server...")
    print("📍 Open your browser at: http://localhost:5000")
    print("\n💡 Press Ctrl+C to stop the server\n")
    
    # Open browser after 1.5 seconds
    Timer(1.5, open_browser).start()
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)

if __name__ == '__main__':
    main()
