"""
Setup script for Local AI Assistant
"""

import os
import sys
import subprocess
from pathlib import Path

def install_ollama():
    """Instructions for installing Ollama"""
    print("\n=== Installing Ollama (Optional but Recommended) ===")
    print("To use local models with Ollama:")
    print("1. Go to https://ollama.ai and download Ollama for your platform")
    print("2. Install and start Ollama")
    print("3. Run: ollama pull llama2")
    print("4. Or try: ollama pull codellama")
    print("\nOllama provides easy local model management.")

def setup_environment():
    """Set up the Python environment"""
    print("\n=== Setting up Python Environment ===")
    
    # Create virtual environment
    venv_path = Path("venv")
    if not venv_path.exists():
        print("Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", "venv"])
    
    # Get pip executable path
    if sys.platform.startswith("win"):
        pip_path = venv_path / "Scripts" / "pip.exe"
        python_path = venv_path / "Scripts" / "python.exe"
    else:
        pip_path = venv_path / "bin" / "pip"
        python_path = venv_path / "bin" / "python"
    
    # Install requirements
    print("Installing Python packages...")
    try:
        subprocess.run([str(pip_path), "install", "-r", "requirements.txt"], check=True)
        print("✅ Python packages installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing packages: {e}")
        print("You may need to install some packages manually:")
        print("pip install torch transformers fastapi uvicorn requests beautifulsoup4")

def setup_config():
    """Set up configuration"""
    print("\n=== Setting up Configuration ===")
    
    config_dir = Path("config")
    env_file = config_dir / ".env"
    example_file = config_dir / ".env.example"
    
    if not env_file.exists() and example_file.exists():
        print("Creating .env file from template...")
        with open(example_file) as f:
            content = f.read()
        
        with open(env_file, "w") as f:
            f.write(content)
        
        print("✅ Configuration file created")
        print("Edit config/.env to customize your settings")
    else:
        print("Configuration file already exists")

def create_directories():
    """Create necessary directories"""
    print("\n=== Creating Directories ===")
    
    directories = [
        "data/models",
        "data/training", 
        "data/knowledge",
        "src/web/static",
        "src/web/templates"
    ]
    
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {dir_path}")

def show_usage_instructions():
    """Show usage instructions"""
    print("\n" + "="*60)
    print("🤖 LOCAL AI ASSISTANT SETUP COMPLETE!")
    print("="*60)
    
    print("\n📋 QUICK START:")
    print("1. Activate virtual environment:")
    if sys.platform.startswith("win"):
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    
    print("\n2. Start the assistant:")
    print("   python src/api/main.py")
    
    print("\n3. Open your browser to:")
    print("   http://localhost:8000")
    
    print("\n🔧 OPTIONAL SETUP:")
    print("• Install Ollama for better local models")
    print("• Edit config/.env for API keys and settings")
    print("• Install ChromeDriver for advanced web scraping")
    
    print("\n📚 FEATURES:")
    print("• Chat with AI using local models")
    print("• Train the AI with examples and feedback")
    print("• Real-time internet access and news updates")
    print("• Vector-based knowledge base")
    print("• Web interface and API endpoints")
    
    print("\n🛠️ TROUBLESHOOTING:")
    print("• If torch installation fails, visit: https://pytorch.org")
    print("• For GPU support, install CUDA-compatible torch")
    print("• Some features require additional packages (see requirements.txt)")

def main():
    """Main setup function"""
    print("🤖 Local AI Assistant Setup")
    print("=" * 50)
    
    try:
        create_directories()
        setup_config()
        setup_environment()
        install_ollama()
        show_usage_instructions()
        
    except KeyboardInterrupt:
        print("\n❌ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
