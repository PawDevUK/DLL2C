"""
Simple startup script for the AI Assistant
This script starts the web interface without requiring complex setup
"""

print("🤖 Starting Local AI Assistant...")
print("=" * 50)

try:
    import sys
    import os
    from pathlib import Path
    import subprocess
    
    # Set up the environment
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    # Add src to Python path
    sys.path.insert(0, str(project_root / "src"))
    
    print("✅ Environment configured")
    print("🚀 Starting web server...")
    print("📍 Open your browser to: http://localhost:8000")
    print("⏹️  Press Ctrl+C to stop")
    print("-" * 50)
    
    # Start the FastAPI server
    os.system("venv\\Scripts\\python.exe src\\api\\main.py")
    
except KeyboardInterrupt:
    print("\n🛑 AI Assistant stopped by user")
except Exception as e:
    print(f"❌ Error starting AI Assistant: {e}")
    print("\n💡 Troubleshooting:")
    print("1. Make sure you've run setup.py first")
    print("2. Check that the virtual environment is activated")
    print("3. Install missing dependencies: pip install -r requirements.txt")
