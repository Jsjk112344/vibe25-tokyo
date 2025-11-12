# google_setup_guide.py - Interactive Google API setup
import os
import json
from datetime import datetime

def check_google_setup():
    """Check current Google API setup status"""
    print("🔍 GOOGLE API SETUP STATUS CHECK")
    print("=" * 40)
    
    # Check for credentials.json
    if os.path.exists('credentials.json'):
        print("✅ credentials.json found")
        try:
            with open('credentials.json', 'r') as f:
                creds_data = json.load(f)
                print(f"   Project ID: {creds_data.get('installed', {}).get('project_id', 'Unknown')}")
        except:
            print("⚠️  credentials.json exists but may be corrupted")
    else:
        print("❌ credentials.json NOT found")
    
    # Check for token.json (user auth)
    if os.path.exists('token.json'):
        print("✅ token.json found (user authenticated)")
    else:
        print("❌ token.json NOT found (not authenticated)")
    
    print("\n" + "=" * 40)
    
    if not os.path.exists('credentials.json'):
        print_setup_instructions()
    else:
        print("🎉 Google API setup complete!")
        print("You can now run the full context extractor.")

def print_setup_instructions():
    """Print detailed setup instructions"""
    print("\n📋 TO ENABLE REAL GOOGLE API INTEGRATION:")
    print("-" * 50)
    print("1. Go to: https://console.cloud.google.com/")
    print("2. Create new project or select existing")
    print("3. Enable these APIs:")
    print("   • Gmail API")
    print("   • Google Calendar API") 
    print("   • Google Docs API")
    print("4. Go to 'Credentials' → 'Create Credentials' → 'OAuth 2.0 Client IDs'")
    print("5. Application type: 'Desktop application'")
    print("6. Download the JSON file")
    print("7. Rename it to 'credentials.json'")
    print("8. Place it in this directory")
    print("\n💡 After setup, run: python context_extractor.py")
    print("   The first time will open a browser for authentication")

if __name__ == "__main__":
    check_google_setup()