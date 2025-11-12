# test_api.py - Test the production API locally
import requests
import json

def test_api():
    base_url = "http://localhost:5000"
    
    print("🧪 Testing Context Layer API")
    print("=" * 40)
    
    # Test 1: Health check
    try:
        response = requests.get(f"{base_url}/api/health")
        print(f"✅ Health Check: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"❌ Health Check Failed: {e}")
    
    print()
    
    # Test 2: Get meetings
    try:
        response = requests.get(f"{base_url}/api/meetings")
        print(f"✅ Get Meetings: {response.status_code}")
        meetings = response.json()
        print(f"   Found {len(meetings['meetings'])} meetings:")
        for meeting in meetings['meetings']:
            print(f"   • {meeting['title']} (Risk: {meeting['risk_level']})")
    except Exception as e:
        print(f"❌ Get Meetings Failed: {e}")
    
    print()
    
    # Test 3: Get context for SMS meeting
    try:
        response = requests.get(f"{base_url}/api/meeting-context/demo_sms_meeting")
        print(f"✅ Get Context: {response.status_code}")
        context = response.json()['context']
        print(f"   Meeting: {context['title']}")
        print(f"   Industry: {context['translation_hints']['industry']}")
        print(f"   Key Terms: {len(context['key_terms'])}")
        print(f"   Ambiguous Terms: {len(context['translation_hints']['ambiguous_terms'])}")
        
        # Show translation warnings
        print("\n   🚨 Translation Warnings:")
        for term, explanation in context['translation_hints']['ambiguous_terms'].items():
            print(f"      '{term}' → {explanation}")
            
    except Exception as e:
        print(f"❌ Get Context Failed: {e}")
    
    print()
    
    # Test 4: Translation preview
    try:
        test_text = "Send me the text about the SMS feature"
        payload = {
            "text": test_text,
            "meeting_id": "demo_sms_meeting"
        }
        response = requests.post(f"{base_url}/api/translation-preview", json=payload)
        print(f"✅ Translation Preview: {response.status_code}")
        preview = response.json()['preview']
        print(f"   Original: {preview['original_text']}")
        print(f"   Improvements: {len(preview['improvements'])}")
        for improvement in preview['improvements']:
            print(f"      • {improvement}")
            
    except Exception as e:
        print(f"❌ Translation Preview Failed: {e}")

if __name__ == "__main__":
    test_api()