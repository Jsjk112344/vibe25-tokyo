#!/usr/bin/env python3
"""
🚀 Context Layer Setup Script
Run this after cloning to get everything working!
"""

import os
import sys
import subprocess
import platform

def main():
    print("🚀 Context Layer Setup")
    print("=" * 30)
    
    # Check Python version
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor} detected")
    else:
        print(f"❌ Python 3.8+ required, found {version.major}.{version.minor}")
        return
    
    # Create virtual environment
    if not os.path.exists("venv"):
        print("📦 Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print("✅ Virtual environment created")
    
    # Install dependencies
    print("� Installing dependencies...")
    system = platform.system()
    if system == "Windows":
        pip_cmd = "venv\\Scripts\\pip.exe"
    else:
        pip_cmd = "venv/bin/pip"
    
    subprocess.run([pip_cmd, "install", "-r", "requirements.txt"], check=True)
    print("✅ Dependencies installed")
    
    # Check for required files
    print("\n📋 Configuration Check:")
    
    if os.path.exists(".env"):
        print("✅ .env file found")
    else:
        print("❌ .env file missing")
        print("📝 Copy .env.example to .env and add your Dedalus API key")
    
    if os.path.exists("credentials.json"):
        print("✅ credentials.json found")
    else:
        print("❌ credentials.json missing")
        print("� Download from Google Cloud Console and place here")
    
    # Show next steps
    print("\n🎉 Setup Complete!")
    print("\n📋 Next Steps:")
    print("1. Copy .env.example to .env and add your Dedalus API key")
    print("2. Download credentials.json from Google Cloud Console")
    print("3. Run: python test_dedalus.py")
    print("4. Run: python vercel_api.py")

if __name__ == "__main__":
    main()