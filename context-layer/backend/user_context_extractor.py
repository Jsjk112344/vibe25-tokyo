# user_context_extractor.py - User-specific context extraction
import asyncio
import json
import re
from datetime import datetime, timedelta
from dedalus_labs import AsyncDedalus, DedalusRunner
from googleapiclient.discovery import build
from backend.auth import get_user_google_credentials


def get_user_upcoming_meetings(user, num_meetings=10):
    """Fetch upcoming meetings for a specific user"""
    creds = get_user_google_credentials(user)

    if not creds:
        raise ValueError("User does not have valid Google credentials")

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
            'attachments': event.get('attachments', [])
        }
        meetings.append(meeting)

    return meetings


def extract_all_document_links(meeting):
    """Extract all Google Doc links from meeting"""
    doc_pattern = r'https://docs\.google\.com/document/d/([a-zA-Z0-9-_]+)'

    links = set()

    # Extract from description
    if meeting.get('description'):
        matches = re.findall(doc_pattern, meeting['description'])
        links.update([f"https://docs.google.com/document/d/{m}" for m in matches])

    # Extract from attachments
    for attachment in meeting.get('attachments', []):
        file_url = attachment.get('fileUrl', '')
        if 'docs.google.com' in file_url:
            matches = re.findall(doc_pattern, file_url)
            links.update([f"https://docs.google.com/document/d/{m}" for m in matches])

    return list(links)


def get_document_content(user, doc_url):
    """Fetch content from Google Doc for a specific user"""
    creds = get_user_google_credentials(user)

    if not creds:
        return ""

    try:
        # Extract document ID from URL
        doc_id = doc_url.split('/d/')[1].split('/')[0] if '/d/' in doc_url else doc_url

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
        print(f"Error fetching document {doc_url}: {e}")
        return ""


async def generate_smart_email_queries(user, meeting, doc_contents=""):
    """Generate smart email search queries using AI"""
    try:
        client = AsyncDedalus()
        runner = DedalusRunner(client)

        meeting_info = f"""
        Meeting Title: {meeting.get('title', '')}
        Description: {meeting.get('description', '')}
        Attendees: {', '.join(meeting.get('attendees', []))}

        Document Content Preview: {doc_contents[:500]}
        """

        prompt = f"""
        Analyze this meeting and generate 10-15 smart email search terms to find related emails.

        {meeting_info}

        Generate search terms that will find emails discussing:
        1. Technical terms and project names mentioned
        2. Key topics and features
        3. Implementation details
        4. Decision points and discussions

        Return ONLY a JSON array of strings, no explanation:
        ["search term 1", "search term 2", ...]

        Make terms specific and likely to appear in email subjects or bodies.
        """

        response = await runner.run(
            input=prompt,
            model="openai/gpt-4o-mini"
        )

        # Parse JSON response
        result = response.final_output.strip()
        result = result.replace('```json', '').replace('```', '').strip()

        try:
            search_terms = json.loads(result)
            return search_terms[:15]  # Limit to 15 terms
        except json.JSONDecodeError:
            # Fallback to basic terms
            return [meeting.get('title', 'meeting')[:30]]

    except Exception as e:
        print(f"Error generating smart queries: {e}")
        return [meeting.get('title', 'meeting')[:30]]


def search_user_emails(user, query, max_results=10):
    """Search user's Gmail with a specific query"""
    creds = get_user_google_credentials(user)

    if not creds:
        return []

    service = build('gmail', 'v1', credentials=creds)

    try:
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
            date = next((h['value'] for h in headers if h['name'] == 'Date'), '')

            # Get email body
            body = ""
            payload = message.get('payload', {})

            if 'parts' in payload:
                for part in payload['parts']:
                    if part.get('mimeType') == 'text/plain':
                        import base64
                        data = part.get('body', {}).get('data', '')
                        if data:
                            body = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                            break
            elif 'body' in payload and payload['body'].get('data'):
                import base64
                body = base64.urlsafe_b64decode(
                    payload['body']['data']
                ).decode('utf-8', errors='ignore')

            email_data.append({
                'subject': subject,
                'from': from_email,
                'date': date,
                'body': body[:1000]  # First 1000 chars
            })

        return email_data

    except Exception as e:
        print(f"Error searching emails with query '{query}': {e}")
        return []


async def get_smart_related_emails(user, meeting, search_terms):
    """Get related emails using smart search strategies"""
    all_emails = []
    seen_subjects = set()

    # Strategy 1: High-priority subject line searches (top 5 terms)
    for term in search_terms[:5]:
        query = f'subject:"{term}"'
        emails = search_user_emails(user, query, max_results=3)

        for email in emails:
            if email['subject'] not in seen_subjects:
                all_emails.append(email)
                seen_subjects.add(email['subject'])

    # Strategy 2: Technical terms in body (next 5 terms)
    for term in search_terms[5:10]:
        if len(all_emails) >= 15:
            break

        query = f'"{term}"'
        emails = search_user_emails(user, query, max_results=2)

        for email in emails:
            if email['subject'] not in seen_subjects:
                all_emails.append(email)
                seen_subjects.add(email['subject'])

    # Strategy 3: Attendee-based search (max 2 attendees)
    attendees = meeting.get('attendees', [])[:2]
    for attendee in attendees:
        if len(all_emails) >= 18:
            break

        query = f'from:{attendee} OR to:{attendee}'
        emails = search_user_emails(user, query, max_results=2)

        for email in emails:
            if email['subject'] not in seen_subjects:
                all_emails.append(email)
                seen_subjects.add(email['subject'])

    return all_emails[:20]  # Return max 20 emails


async def process_user_meeting(user, meeting_id):
    """Process a specific meeting for a user and extract full context"""
    # Get user's meetings
    meetings = get_user_upcoming_meetings(user, num_meetings=20)

    # Find the specific meeting
    meeting = None
    for m in meetings:
        if m['id'] == meeting_id:
            meeting = m
            break

    if not meeting:
        raise ValueError(f"Meeting {meeting_id} not found for user")

    # Extract document links
    doc_links = extract_all_document_links(meeting)

    # Fetch document contents
    doc_contents = ""
    for doc_url in doc_links:
        content = get_document_content(user, doc_url)
        doc_contents += f"\n\n=== Document: {doc_url} ===\n{content}\n"

    # Generate smart search terms
    search_terms = await generate_smart_email_queries(user, meeting, doc_contents)

    # Get related emails
    emails = await get_smart_related_emails(user, meeting, search_terms)

    # Extract context using AI
    context = await extract_meeting_context_with_ai(meeting, emails, doc_contents)

    return context


async def extract_meeting_context_with_ai(meeting, emails, doc_contents):
    """Use AI to extract structured meeting context"""
    client = AsyncDedalus()
    runner = DedalusRunner(client)

    context_input = f"""
    Analyze this meeting and create a structured context for an AI translation system.

    MEETING INFORMATION:
    Title: {meeting.get('title', '')}
    Description: {meeting.get('description', '')}
    Attendees ({len(meeting.get('attendees', []))}): {', '.join(meeting.get('attendees', [])[:5])}
    Time: {meeting.get('start', '')}

    LINKED DOCUMENTS:
    {doc_contents[:2000]}

    RELATED EMAILS ({len(emails)}):
    {json.dumps([{'subject': e['subject'], 'from': e['from'][:50]} for e in emails[:5]], indent=2)}

    Generate a JSON response with this EXACT structure (no markdown, no explanation):
    {{
        "meeting_id": "{meeting.get('id', '')}",
        "title": "{meeting.get('title', '')}",
        "date_time": "{meeting.get('start', '')}",
        "topics": ["topic1", "topic2", "topic3"],
        "key_terms": ["term1", "term2", "term3"],
        "context_summary": "brief summary for AI translator",
        "translation_hints": {{
            "industry": "software/finance/etc",
            "formality": "casual/formal/very formal",
            "cultural_context": "any cultural considerations",
            "ambiguous_terms": {{
                "word": "clarification for this context"
            }}
        }},
        "email_insights": "summary of what emails revealed",
        "attendee_count": {len(meeting.get('attendees', []))},
        "document_count": {len(extract_all_document_links(meeting))},
        "risk_level": "low/medium/high",
        "confidence": 0.85
    }}

    CRITICAL: Output ONLY valid JSON, no backticks or markdown.
    """

    response = await runner.run(
        input=context_input,
        model="openai/gpt-4o-mini"
    )

    # Clean and parse response
    result = response.final_output.strip()
    result = result.replace('```json', '').replace('```', '').strip()

    try:
        context = json.loads(result)
        return context
    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        # Fallback structure
        return {
            "meeting_id": meeting.get('id', ''),
            "title": meeting.get('title', ''),
            "date_time": meeting.get('start', ''),
            "topics": ["Meeting discussion"],
            "key_terms": [],
            "context_summary": meeting.get('description', '')[:200],
            "translation_hints": {
                "industry": "general",
                "formality": "formal",
                "cultural_context": "",
                "ambiguous_terms": {}
            },
            "email_insights": f"Found {len(emails)} related emails",
            "attendee_count": len(meeting.get('attendees', [])),
            "document_count": len(extract_all_document_links(meeting)),
            "risk_level": "medium",
            "confidence": 0.7
        }
