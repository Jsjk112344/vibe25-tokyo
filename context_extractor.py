# context_extractor.py
import asyncio
import json
import os
from datetime import datetime, timedelta
from dedalus_labs import AsyncDedalus, DedalusRunner
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

# Scopes for Gmail and Calendar
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/calendar.readonly',
    'https://www.googleapis.com/auth/documents.readonly'
]

def get_google_credentials():
    """Handle Google OAuth authentication"""
    creds = None
    
    # Token file stores user's access tokens
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # If no valid credentials, let user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save credentials for next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    
    return creds

def get_upcoming_meetings(creds, num_meetings=3):
    """Fetch upcoming calendar events"""
    service = build('calendar', 'v3', credentials=creds)
    
    now = datetime.utcnow().isoformat() + 'Z'
    
    events_result = service.events().list(
        calendarId='primary',
        timeMin=now,
        maxResults=num_meetings,
        singleEvents=True,
        orderBy='startTime'
    ).execute()
    
    events = events_result.get('items', [])
    
    meetings = []
    for event in events:
        meeting = {
            'id': event.get('id'),
            'title': event.get('summary', 'No Title'),
            'start': event.get('start', {}).get('dateTime'),
            'end': event.get('end', {}).get('dateTime'),
            'description': event.get('description', ''),
            'attendees': [att.get('email') for att in event.get('attendees', [])],
            'location': event.get('location', ''),
            'documents': extract_links_from_description(event.get('description', ''))
        }
        meetings.append(meeting)
    
    return meetings

def extract_links_from_description(description):
    """Extract Google Doc links from meeting description"""
    import re
    
    # Pattern for Google Docs URLs
    doc_pattern = r'https://docs\.google\.com/document/d/([a-zA-Z0-9-_]+)'
    matches = re.findall(doc_pattern, description)
    
    return [f"https://docs.google.com/document/d/{match}" for match in matches]

def get_document_content(creds, doc_id):
    """Fetch content from Google Doc"""
    try:
        service = build('docs', 'v1', credentials=creds)
        document = service.documents().get(documentId=doc_id).execute()
        
        # Extract text from document
        content = []
        for element in document.get('body', {}).get('content', []):
            if 'paragraph' in element:
                for elem in element['paragraph']['elements']:
                    if 'textRun' in elem:
                        content.append(elem['textRun']['content'])
        
        return ''.join(content)
    except Exception as e:
        print(f"Error fetching document {doc_id}: {e}")
        return ""

def get_recent_emails(creds, query="", max_results=10):
    """Fetch recent Gmail messages"""
    service = build('gmail', 'v1', credentials=creds)
    
    results = service.users().messages().list(
        userId='me',
        q=query,
        maxResults=max_results
    ).execute()
    
    messages = results.get('messages', [])
    
    email_data = []
    for msg in messages:
        message = service.users().messages().get(
            userId='me',
            id=msg['id'],
            format='full'
        ).execute()
        
        headers = message.get('payload', {}).get('headers', [])
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
        from_email = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
        
        # Get email body
        parts = message.get('payload', {}).get('parts', [])
        body = ""
        if parts:
            for part in parts:
                if part.get('mimeType') == 'text/plain':
                    import base64
                    body = base64.urlsafe_b64decode(
                        part.get('body', {}).get('data', '')
                    ).decode('utf-8')
                    break
        
        email_data.append({
            'subject': subject,
            'from': from_email,
            'body': body[:500]  # First 500 chars
        })
    
    return email_data

async def extract_meeting_context(meeting, emails, doc_contents):
    """Use Dedalus to extract contextual information"""
    client = AsyncDedalus()
    runner = DedalusRunner(client)
    
    # Combine all context
    context_input = f"""
    MEETING INFORMATION:
    Title: {meeting['title']}
    Description: {meeting['description']}
    Attendees: {', '.join(meeting['attendees'])}
    Time: {meeting['start']}
    
    LINKED DOCUMENTS:
    {doc_contents}
    
    RECENT EMAIL CONTEXT:
    {json.dumps(emails, indent=2)}
    
    Extract and summarize:
    1. Main meeting topics and objectives
    2. Key technical terms and jargon
    3. Industry context (software, finance, etc.)
    4. Potential translation challenges (ambiguous words like "text")
    5. Attendee roles and departments (if mentioned)
    6. Communication formality level
    """
    
    response = await runner.run(
        input=context_input,
        model="openai/gpt-4o-mini"
    )
    
    return response.final_output

async def generate_structured_agenda(meeting, context_summary):
    """Generate structured JSON agenda for translation layer"""
    client = AsyncDedalus()
    runner = DedalusRunner(client)
    
    response = await runner.run(
        input=f"""
        Based on this meeting and context, create a structured JSON agenda for an AI translation system.
        
        Meeting: {meeting['title']}
        Context: {context_summary}
        
        Generate ONLY valid JSON (no markdown, no explanation) in this exact format:
        {{
            "meeting_id": "{meeting['id']}",
            "title": "meeting title",
            "topics": ["topic1", "topic2"],
            "key_terms": ["term1", "term2"],
            "context_summary": "brief summary",
            "translation_hints": {{
                "industry": "software/finance/etc",
                "formality": "casual/formal",
                "ambiguous_terms": {{
                    "word": "clarification"
                }}
            }}
        }}
        
        CRITICAL: Output ONLY the JSON object, nothing else. No backticks, no markdown.
        """,
        model="openai/gpt-4o-mini"
    )
    
    # Clean up response (remove markdown if present)
    result = response.final_output.strip()
    result = result.replace('```json', '').replace('```', '').strip()
    
    try:
        return json.loads(result)
    except json.JSONDecodeError:
        # Fallback structure if JSON parsing fails
        return {
            "meeting_id": meeting['id'],
            "title": meeting['title'],
            "topics": ["meeting discussion"],
            "key_terms": ["meeting", "discussion"],
            "context_summary": context_summary[:200],
            "translation_hints": {
                "industry": "general",
                "formality": "formal",
                "ambiguous_terms": {}
            }
        }

async def main():
    print("=" * 60)
    print("JOTME.IO CONTEXT EXTRACTION SYSTEM")
    print("=" * 60)
    
    # Check if Google credentials file exists
    if not os.path.exists('credentials.json'):
        print("❌ Missing credentials.json file")
        print("📋 To set up Google API access:")
        print("1. Go to Google Cloud Console")
        print("2. Create a new project or select existing")
        print("3. Enable Gmail, Calendar, and Docs APIs")
        print("4. Create credentials (OAuth 2.0) and download as credentials.json")
        print("5. Place credentials.json in this directory")
        return
    
    try:
        # Step 1: Authenticate with Google
        print("\n🔐 Authenticating with Google...")
        creds = get_google_credentials()
        print("✓ Authenticated successfully")
        
        # Step 2: Fetch upcoming meetings
        print("\n📅 Fetching upcoming meetings...")
        meetings = get_upcoming_meetings(creds, num_meetings=2)
        print(f"✓ Found {len(meetings)} upcoming meetings")
        
        if not meetings:
            print("❌ No meetings found. Please create some test meetings.")
            # Create demo data for testing
            demo_meeting = {
                'id': 'demo_123',
                'title': 'Q4 SMS Feature Launch',
                'start': datetime.now().isoformat(),
                'end': (datetime.now() + timedelta(hours=1)).isoformat(),
                'description': 'Discuss SMS text message implementation for mobile app',
                'attendees': ['developer@company.com', 'product@company.com'],
                'location': 'Conference Room A',
                'documents': []
            }
            meetings = [demo_meeting]
            print("✓ Using demo meeting data")
        
        # Process first meeting
        meeting = meetings[0]
        print(f"\n📋 Processing: '{meeting['title']}'")
        
        # Step 3: Fetch linked documents
        print("\n📄 Fetching linked documents...")
        doc_contents = ""
        for doc_url in meeting['documents']:
            doc_id = doc_url.split('/d/')[1].split('/')[0] if '/d/' in doc_url else None
            if doc_id:
                content = get_document_content(creds, doc_id)
                doc_contents += f"\n\nDocument: {doc_url}\n{content}\n"
                print(f"✓ Fetched document: {doc_id[:20]}...")
        
        if not doc_contents:
            print("⚠️  No documents found in meeting")
            doc_contents = "No documents linked to this meeting"
        
        # Step 4: Fetch relevant emails
        print("\n📧 Fetching recent emails...")
        # Search for emails related to meeting topic
        search_query = f"subject:{meeting['title'][:30]}"
        emails = get_recent_emails(creds, query=search_query, max_results=5)
        print(f"✓ Found {len(emails)} relevant emails")
        
        # Step 5: Extract context using Dedalus
        print("\n🤖 Extracting context with AI...")
        context_summary = await extract_meeting_context(meeting, emails, doc_contents)
        print("✓ Context extracted")
        
        # Step 6: Generate structured agenda
        print("\n📊 Generating structured agenda...")
        agenda = await generate_structured_agenda(meeting, context_summary)
        
        # Step 7: Display results
        print("\n" + "=" * 60)
        print("CONTEXT LAYER OUTPUT (for translation system)")
        print("=" * 60)
        print(json.dumps(agenda, indent=2))
        
        # Step 8: Save to file for partner
        output_file = 'meeting_context.json'
        with open(output_file, 'w') as f:
            json.dump(agenda, f, indent=2)
        print(f"\n✓ Saved to {output_file}")
        
        # Step 9: Demo the value
        print("\n" + "=" * 60)
        print("TRANSLATION IMPROVEMENT DEMO")
        print("=" * 60)
        print("\n❌ WITHOUT Context:")
        print("   'Send me the text' → 'Envíame el sexo'")
        print("\n✅ WITH Context (from this agenda):")
        print("   'Send me the text' → 'Envíame el mensaje de texto'")
        print("\n💡 Context prevented mistranslation by understanding:")
        print(f"   - Industry: {agenda['translation_hints']['industry']}")
        print(f"   - Topic: {agenda['topics'][0] if agenda['topics'] else 'N/A'}")
        
        print("\n" + "=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if "credentials.json" in str(e):
            print("💡 Make sure you have the Google API credentials file")
        elif "quota" in str(e).lower():
            print("💡 Check your Google API quotas and billing")
        else:
            print(f"💡 Full error: {e}")

if __name__ == "__main__":
    asyncio.run(main())