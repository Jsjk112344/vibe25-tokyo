# meeting_selector.py - Target specific meetings for context extraction
import asyncio
import json
import os
import sys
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
    
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    
    return creds

def list_upcoming_meetings(creds, days_ahead=7, max_results=10):
    """List upcoming meetings for user selection"""
    service = build('calendar', 'v3', credentials=creds)
    
    now = datetime.utcnow().isoformat() + 'Z'
    time_max = (datetime.utcnow() + timedelta(days=days_ahead)).isoformat() + 'Z'
    
    print(f"📅 Fetching meetings for next {days_ahead} days...")
    
    events_result = service.events().list(
        calendarId='primary',
        timeMin=now,
        timeMax=time_max,
        maxResults=max_results,
        singleEvents=True,
        orderBy='startTime'
    ).execute()
    
    events = events_result.get('items', [])
    
    if not events:
        print("❌ No upcoming meetings found")
        return []
    
    print(f"\n📋 Found {len(events)} upcoming meetings:")
    print("-" * 60)
    
    meetings = []
    for i, event in enumerate(events):
        start_time = event.get('start', {}).get('dateTime', event.get('start', {}).get('date'))
        title = event.get('summary', 'No Title')
        attendees = event.get('attendees', [])
        
        # Parse start time
        if start_time:
            try:
                if 'T' in start_time:
                    dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                    formatted_time = dt.strftime('%m/%d %I:%M %p')
                else:
                    dt = datetime.fromisoformat(start_time)
                    formatted_time = dt.strftime('%m/%d (All Day)')
            except:
                formatted_time = start_time
        else:
            formatted_time = "Unknown time"
        
        meeting_info = {
            'index': i,
            'id': event.get('id'),
            'title': title,
            'start': start_time,
            'end': event.get('end', {}).get('dateTime'),
            'description': event.get('description', ''),
            'attendees': [att.get('email', 'unknown@email.com') for att in attendees],
            'location': event.get('location', ''),
            'formatted_time': formatted_time,
            'attachments': event.get('attachments', [])
        }
        meetings.append(meeting_info)
        
        print(f"{i:2d}. [{formatted_time}] {title}")
        if attendees:
            print(f"    👥 {len(attendees)} attendees")
        if event.get('description'):
            desc_preview = event.get('description', '')[:100]
            print(f"    📝 {desc_preview}{'...' if len(event.get('description', '')) > 100 else ''}")
        print()
    
    return meetings

def extract_all_document_links(meeting):
    """Extract Google Doc links from meeting description AND attachments"""
    import re
    
    doc_links = []
    doc_pattern = r'https://docs\.google\.com/document/d/([a-zA-Z0-9-_]+)'
    
    # Check description for links
    description = meeting.get('description', '')
    if description:
        matches = re.findall(doc_pattern, description)
        doc_links.extend([f"https://docs.google.com/document/d/{match}" for match in matches])
    
    # Check attachments for Google Docs
    attachments = meeting.get('attachments', [])
    for attachment in attachments:
        file_url = attachment.get('fileUrl', '')
        if 'docs.google.com/document' in file_url:
            # Extract document ID from attachment URL
            match = re.search(doc_pattern, file_url)
            if match:
                doc_links.append(f"https://docs.google.com/document/d/{match.group(1)}")
    
    # Remove duplicates while preserving order
    unique_links = []
    for link in doc_links:
        if link not in unique_links:
            unique_links.append(link)
    
    return unique_links

def extract_links_from_description(description):
    """Legacy function - kept for backward compatibility"""
    import re
    
    doc_pattern = r'https://docs\.google\.com/document/d/([a-zA-Z0-9-_]+)'
    matches = re.findall(doc_pattern, description)
    
    return [f"https://docs.google.com/document/d/{match}" for match in matches]

def get_document_content(creds, doc_id):
    """Fetch content from Google Doc"""
    try:
        service = build('docs', 'v1', credentials=creds)
        document = service.documents().get(documentId=doc_id).execute()
        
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

async def generate_smart_email_queries(meeting, doc_contents=""):
    """Use AI to generate intelligent email search queries based on meeting context"""
    client = AsyncDedalus()
    runner = DedalusRunner(client)
    
    context_input = f"""
    MEETING CONTEXT:
    Title: {meeting['title']}
    Description: {meeting['description']}
    Attendees: {', '.join(meeting['attendees'])}
    
    DOCUMENT CONTENT:
    {doc_contents[:2000] if doc_contents else 'No documents'}
    
    Based on this meeting context, generate email search terms that would find ALL relevant emails.
    Consider:
    - Technical terms and project names
    - Feature names and components
    - Team names and departments
    - Related products or services
    - Implementation phases
    - Testing and rollout terms
    
    Generate a JSON list of search terms/phrases (max 15) that would catch relevant emails:
    {{
        "search_terms": [
            "term1",
            "term2", 
            "technical term",
            "project name",
            "feature name"
        ]
    }}
    
    Output ONLY the JSON, no explanation.
    """
    
    try:
        response = await runner.run(
            input=context_input,
            model="openai/gpt-4o-mini"
        )
        
        result = response.final_output.strip()
        result = result.replace('```json', '').replace('```', '').strip()
        
        import json
        search_data = json.loads(result)
        return search_data.get('search_terms', [])
        
    except Exception as e:
        print(f"⚠️  AI search term generation failed: {e}")
        # Fallback to basic terms
        basic_terms = []
        if meeting['title']:
            basic_terms.extend(meeting['title'].split()[:5])
        if meeting['description']:
            basic_terms.extend(meeting['description'].split()[:10])
        return list(set(basic_terms))[:10]

def get_related_emails(creds, meeting_title, meeting_attendees, max_results=10):
    """Legacy function - kept for compatibility"""
    search_queries = []
    
    # Search by meeting title keywords
    title_words = meeting_title.split()[:3]
    if title_words:
        title_query = ' '.join(title_words)
        search_queries.append(f'subject:"{title_query}"')
    
    # Search by attendee emails
    for attendee in meeting_attendees[:3]:
        if '@' in attendee:
            search_queries.append(f'from:{attendee} OR to:{attendee}')
    
    return search_queries

async def get_smart_related_emails(creds, meeting, doc_contents="", max_results=20):
    """Enhanced AI-powered email search"""
    service = build('gmail', 'v1', credentials=creds)
    
    print("🤖 Using AI to generate smart email search queries...")
    
    # Generate intelligent search terms using AI
    search_terms = await generate_smart_email_queries(meeting, doc_contents)
    
    print(f"🔍 AI generated {len(search_terms)} search terms:")
    for i, term in enumerate(search_terms[:8]):  # Show first 8
        print(f"   {i+1}. '{term}'")
    if len(search_terms) > 8:
        print(f"   ... and {len(search_terms) - 8} more")
    
    # Create optimized search queries (limit to avoid API rate limits)
    search_queries = []
    
    # 1. High-priority: Subject line searches with top terms
    priority_terms = search_terms[:5]  # Use only top 5 terms
    for term in priority_terms:
        if len(term.strip()) > 2:  # Skip very short terms
            search_queries.append(f'subject:"{term}"')
    
    # 2. Technical terms in email body (limit to 3 most relevant)
    technical_terms = [term for term in search_terms if any(keyword in term.lower() 
                      for keyword in ['sms', 'api', 'feature', 'implementation', 'testing', 'beta', 'rollout'])]
    for term in technical_terms[:3]:
        if len(term.strip()) > 3:
            search_queries.append(f'"{term}"')
    
    # 3. Attendee-based searches (limit to 2 attendees)  
    for attendee in meeting['attendees'][:2]:
        if '@' in attendee and '.' in attendee:  # Basic email validation
            search_queries.append(f'from:{attendee} OR to:{attendee}')
    
    # 4. Recent date-based searches (only top 2 terms)
    from datetime import datetime, timedelta
    last_month = (datetime.now() - timedelta(days=30)).strftime('%Y/%m/%d')
    for term in search_terms[:2]:  # Use only top 2 terms with date filter
        if len(term.strip()) > 4:  # Longer terms only
            search_queries.append(f'"{term}" after:{last_month}')
    
    # Limit total queries to 12 to avoid rate limits
    search_queries = search_queries[:12]
    
    print(f"📧 Executing {len(search_queries)} targeted email searches...")
    
    all_emails = []
    
    # Calculate safe maxResults per query (minimum 1, maximum 10)
    queries_per_batch = min(len(search_queries), 20)  # Limit concurrent queries
    results_per_query = max(1, min(10, max_results // queries_per_batch))
    
    print(f"   📊 {results_per_query} results per query, processing {queries_per_batch} queries")
    
    for i, query in enumerate(search_queries):
        if i >= queries_per_batch:  # Limit total queries to avoid API limits
            break
            
        try:
            print(f"   🔍 Query {i+1}/{min(len(search_queries), queries_per_batch)}: {query[:50]}...")
            
            results = service.users().messages().list(
                userId='me',
                q=query,
                maxResults=results_per_query
            ).execute()
            
            messages = results.get('messages', [])
            
            for msg in messages:
                message = service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='full'
                ).execute()
                
                headers = message.get('payload', {}).get('headers', [])
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                from_email = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
                date = next((h['value'] for h in headers if h['name'] == 'Date'), 'Unknown')
                
                # Get email body
                body = ""
                payload = message.get('payload', {})
                
                if payload.get('body', {}).get('data'):
                    import base64
                    body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')
                elif payload.get('parts'):
                    for part in payload['parts']:
                        if part.get('mimeType') == 'text/plain' and part.get('body', {}).get('data'):
                            import base64
                            body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                            break
                
                all_emails.append({
                    'subject': subject,
                    'from': from_email,
                    'date': date,
                    'body': body[:1000]  # First 1000 chars
                })
                
        except Exception as e:
            print(f"   ⚠️  Query failed: {str(e)[:100]}...")
            continue
    
    # Remove duplicates based on subject
    unique_emails = []
    seen_subjects = set()
    for email in all_emails:
        if email['subject'] not in seen_subjects:
            unique_emails.append(email)
            seen_subjects.add(email['subject'])
    
    print(f"📧 Found {len(unique_emails)} related emails")
    return unique_emails[:max_results]

async def process_selected_meeting(meeting, emails, doc_contents):
    """Process the selected meeting with Dedalus AI"""
    print(f"\n🤖 Processing meeting: '{meeting['title']}'")
    print("-" * 50)
    
    client = AsyncDedalus()
    runner = DedalusRunner(client)
    
    # Combine all context
    context_input = f"""
    MEETING INFORMATION:
    Title: {meeting['title']}
    Date/Time: {meeting['formatted_time']}
    Description: {meeting['description']}
    Attendees: {', '.join(meeting['attendees'])}
    Location: {meeting['location']}
    
    LINKED DOCUMENTS:
    {doc_contents if doc_contents else 'No documents found'}
    
    RELATED EMAILS ({len(emails)} found):
    {json.dumps(emails, indent=2)}
    
    Based on this meeting context, extract and summarize:
    1. Main meeting topics and objectives
    2. Key technical terms and industry jargon
    3. Industry/domain context (software, finance, marketing, etc.)
    4. Potential translation challenges (ambiguous words, technical terms)
    5. Communication formality level
    6. Cultural context clues
    """
    
    try:
        context_response = await runner.run(
            input=context_input,
            model="openai/gpt-4o-mini"
        )
        
        print("✅ Context extraction successful!")
        
        # Generate structured agenda
        agenda_input = f"""
        Create a structured JSON agenda for AI translation system based on this analysis:
        
        Meeting: {meeting['title']}
        Context Analysis: {context_response.final_output}
        
        Generate ONLY valid JSON in this format:
        {{
            "meeting_id": "{meeting['id']}",
            "title": "{meeting['title']}",
            "date_time": "{meeting['formatted_time']}",
            "topics": ["topic1", "topic2", "topic3"],
            "key_terms": ["term1", "term2", "term3"],
            "context_summary": "brief summary of meeting purpose and content",
            "translation_hints": {{
                "industry": "primary industry/domain",
                "formality": "casual/formal/professional",
                "cultural_context": "any cultural nuances",
                "ambiguous_terms": {{
                    "word1": "clarification for translation",
                    "word2": "clarification for translation"
                }}
            }},
            "email_insights": "key insights from related emails",
            "attendee_count": {len(meeting['attendees'])}
        }}
        
        Output ONLY the JSON, no markdown or explanation.
        """
        
        agenda_response = await runner.run(
            input=agenda_input,
            model="openai/gpt-4o-mini"
        )
        
        # Parse JSON response
        result = agenda_response.final_output.strip()
        result = result.replace('```json', '').replace('```', '').strip()
        
        try:
            agenda = json.loads(result)
        except json.JSONDecodeError:
            # Fallback structure
            agenda = {
                "meeting_id": meeting['id'],
                "title": meeting['title'],
                "date_time": meeting['formatted_time'],
                "topics": ["meeting discussion"],
                "key_terms": ["meeting", "discussion"],
                "context_summary": context_response.final_output[:200],
                "translation_hints": {
                    "industry": "general",
                    "formality": "professional",
                    "cultural_context": "business meeting context",
                    "ambiguous_terms": {}
                },
                "email_insights": f"Found {len(emails)} related emails",
                "attendee_count": len(meeting['attendees'])
            }
        
        return agenda
        
    except Exception as e:
        print(f"❌ Error processing meeting: {e}")
        return None

async def main():
    print("🎯 TARGETED MEETING CONTEXT EXTRACTOR")
    print("=" * 50)
    
    # Check for Google credentials
    if not os.path.exists('credentials.json'):
        print("❌ Missing credentials.json file")
        print("💡 Run: python google_setup_guide.py for setup instructions")
        return
    
    try:
        # Authenticate
        print("🔐 Authenticating with Google...")
        creds = get_google_credentials()
        print("✅ Authentication successful!")
        
        # List meetings
        meetings = list_upcoming_meetings(creds, days_ahead=14, max_results=15)
        
        if not meetings:
            print("❌ No meetings found to process")
            return
        
        # Let user select meeting
        print("📋 Select a meeting to analyze:")
        try:
            choice = input("Enter meeting number (0-{}, or 'q' to quit): ".format(len(meetings)-1))
            if choice.lower() == 'q':
                return
            
            meeting_index = int(choice)
            if meeting_index < 0 or meeting_index >= len(meetings):
                print("❌ Invalid selection")
                return
                
        except ValueError:
            print("❌ Invalid input")
            return
        
        selected_meeting = meetings[meeting_index]
        print(f"\n✅ Selected: {selected_meeting['title']}")
        
        # Fetch linked documents from BOTH description AND attachments
        print("\n📄 Fetching linked documents...")
        
        # Show what we're looking for
        if selected_meeting.get('attachments'):
            print(f"📎 Found {len(selected_meeting['attachments'])} attachment(s)")
            for att in selected_meeting['attachments']:
                print(f"   • {att.get('title', 'Unnamed')} ({att.get('mimeType', 'unknown type')})")
        
        documents = extract_all_document_links(selected_meeting)
        doc_contents = ""
        
        if documents:
            print(f"🔗 Found {len(documents)} Google Doc link(s):")
            for doc_url in documents:
                print(f"   • {doc_url}")
        
        for doc_url in documents:
            doc_id = doc_url.split('/d/')[1].split('/')[0] if '/d/' in doc_url else None
            if doc_id:
                content = get_document_content(creds, doc_id)
                if content:
                    doc_contents += f"\n\nDocument: {doc_url}\n{content}\n"
                    print(f"✅ Fetched content from document: {doc_id[:20]}... ({len(content)} chars)")
                else:
                    print(f"⚠️  No content retrieved from document: {doc_id[:20]}...")
        
        if not doc_contents:
            print("ℹ️  No Google Docs content found (checked description and attachments)")
        
        # Fetch related emails using AI-powered search
        print("\n📧 Fetching related emails with AI-enhanced search...")
        emails = await get_smart_related_emails(
            creds, 
            selected_meeting, 
            doc_contents,
            max_results=15
        )
        
        # Process with AI
        agenda = await process_selected_meeting(selected_meeting, emails, doc_contents)
        
        if agenda:
            # Display results
            print("\n" + "=" * 60)
            print("🎯 TARGETED CONTEXT ANALYSIS RESULTS")
            print("=" * 60)
            print(json.dumps(agenda, indent=2))
            
            # Save results
            filename = f"meeting_analysis_{selected_meeting['id'][:10]}.json"
            with open(filename, 'w') as f:
                json.dump(agenda, f, indent=2)
            
            print(f"\n✅ Results saved to: {filename}")
            
            # Show translation improvement example
            print("\n" + "=" * 50)
            print("🌐 TRANSLATION CONTEXT EXAMPLE")
            print("=" * 50)
            
            if agenda.get('translation_hints', {}).get('ambiguous_terms'):
                for term, clarification in agenda['translation_hints']['ambiguous_terms'].items():
                    print(f"💡 '{term}' → {clarification}")
            else:
                print("💡 Context provides industry and formality guidance for better translations")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        if "credentials" in str(e).lower():
            print("💡 Check your Google API setup")
        print(f"Full error: {e}")

if __name__ == "__main__":
    asyncio.run(main())