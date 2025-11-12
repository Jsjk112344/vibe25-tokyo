#!/usr/bin/env python3
"""
Quick setup script for Context Layer project
Helps users get started quickly with proper environment setup
"""

import os
import sys
import subprocess
import platform

def run_command(command, description):
    """Run a command with user feedback"""
    print(f"⚙️  {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        return False

def check_python_version():
    """Check if Python version is 3.8+"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
        return True
    else:
        print(f"❌ Python 3.8+ required, found {version.major}.{version.minor}.{version.micro}")
        return False

def setup_virtual_environment():
    """Create and activate virtual environment"""
    if not os.path.exists("venv"):
        print("📦 Creating virtual environment...")
        if run_command("python -m venv venv", "Virtual environment creation"):
            print("✅ Virtual environment created")
        else:
            return False
    else:
        print("✅ Virtual environment already exists")
    
    # Provide activation instructions
    system = platform.system()
    if system == "Windows":
        activate_cmd = "venv\\Scripts\\activate"
    else:
        activate_cmd = "source venv/bin/activate"
    
    print(f"💡 To activate virtual environment, run: {activate_cmd}")
    return True

def install_dependencies():
    """Install required packages"""
    system = platform.system()
    if system == "Windows":
        pip_cmd = "venv\\Scripts\\pip"
    else:
        pip_cmd = "venv/bin/pip"
    
    return run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies")

def check_env_file():
    """Check if .env file exists and guide user"""
    if os.path.exists(".env"):
        print("✅ .env file found")
        # Check if it has the required key
        with open(".env", "r") as f:
            content = f.read()
            if "DEDALUS_API_KEY" in content:
                print("✅ DEDALUS_API_KEY found in .env")
                return True
            else:
                print("⚠️  DEDALUS_API_KEY not found in .env file")
                return False
    else:
        print("❌ .env file not found")
        print("📝 Please create .env file with: DEDALUS_API_KEY=your_api_key_here")
        return False

def check_google_credentials():
    """Check if Google credentials exist"""
    if os.path.exists("credentials.json"):
        print("✅ Google credentials.json found")
        return True
    else:
        print("⚠️  credentials.json not found (optional for demo mode)")
        print("💡 For full functionality, download from Google Cloud Console")
        return False

def main():
    """Main setup process"""
    print("🚀 Context Layer Setup Script")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Setup virtual environment
    if not setup_virtual_environment():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Check configuration
    env_ok = check_env_file()
    google_ok = check_google_credentials()
    
    print("\n📋 Setup Summary:")
    print("=" * 40)
    print("✅ Virtual environment: Ready")
    print("✅ Dependencies: Installed")
    print(f"{'✅' if env_ok else '❌'} Environment config: {'Ready' if env_ok else 'Needs setup'}")
    print(f"{'✅' if google_ok else '⚠️ '} Google credentials: {'Ready' if google_ok else 'Optional'}")
    
    if env_ok:
        print("\n🎉 Setup complete! You can now run:")
        print("   python test_dedalus.py")
        print("   python vercel_api.py")
    else:
        print("\n⚠️  Please configure .env file with your Dedalus API key")
    
    print("\n📚 See README.md for detailed instructions")

if __name__ == "__main__":
    main()