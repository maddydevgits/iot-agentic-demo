#!/usr/bin/env python3
"""
Setup script for IoT Agentic AI Demo
"""

import os
import sys
import subprocess

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_requirements():
    """Install required packages"""
    print("📦 Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All packages installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install packages")
        sys.exit(1)

def check_env_file():
    """Check if environment file exists"""
    if not os.path.exists(".env"):
        print("⚠️  .env file not found")
        print("📝 Creating .env file from template...")
        
        with open("env_example.txt", "r") as f:
            content = f.read()
        
        with open(".env", "w") as f:
            f.write(content)
        
        print("✅ .env file created")
        print("🔑 Please edit .env file and add your OpenAI API key")
        return False
    else:
        print("✅ .env file found")
        return True

def check_openai_key():
    """Check if OpenAI API key is set"""
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        print("⚠️  OpenAI API key not set")
        print("🔑 Please set OPENAI_API_KEY in your .env file")
        return False
    else:
        print("✅ OpenAI API key configured")
        return True

def main():
    """Main setup function"""
    print("🚀 Setting up IoT Agentic AI Demo...")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Install requirements
    install_requirements()
    
    # Check environment file
    env_exists = check_env_file()
    
    # Check OpenAI key
    if env_exists:
        check_openai_key()
    
    print("=" * 50)
    print("🎉 Setup complete!")
    print("\n📋 Next steps:")
    print("1. Make sure your OpenAI API key is set in .env file")
    print("2. Run: python app.py")
    print("3. Open your browser to: http://localhost:5000")
    print("\n💡 The demo will simulate IoT devices and use AI to monitor and control them!")

if __name__ == "__main__":
    main()
