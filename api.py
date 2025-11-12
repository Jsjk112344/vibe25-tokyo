# api.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import asyncio
import os
from context_extractor import (
    get_google_credentials,
    get_upcoming_meetings,
    get_document_content,
    get_recent_emails,
    extract_meeting_context,
    generate_structured_agenda
)

app = Flask(__name__)
CORS(app)

@app.route('/api/meeting-context', methods=['GET'])
def get_context():
    """
    Endpoint for partner to get meeting context
    Query params: meeting_index (default: 0 for next meeting)
    """
    try:
        # Check if Google credentials exist
        if not os.path.exists('credentials.json'):
            return jsonify({
                "success": False,
                "error": "Google API credentials not configured. Please add credentials.json file."
            }), 500
        
        # Get credentials
        creds = get_google_credentials()
        
        # Fetch meetings
        meeting_index = int(request.args.get('meeting_index', 0))
        meetings = get_upcoming_meetings(creds, num_meetings=5)
        
        # Use demo data if no meetings found
        if not meetings:
            from datetime import datetime, timedelta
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
        
        if meeting_index >= len(meetings):
            return jsonify({
                "success": False,
                "error": "Meeting index out of range"
            }), 404
        
        meeting = meetings[meeting_index]
        
        # Fetch documents
        doc_contents = ""
        for doc_url in meeting['documents']:
            doc_id = doc_url.split('/d/')[1].split('/')[0] if '/d/' in doc_url else None
            if doc_id:
                content = get_document_content(creds, doc_id)
                doc_contents += f"\n{content}\n"
        
        if not doc_contents:
            doc_contents = "No documents linked to this meeting"
        
        # Fetch emails
        search_query = f"subject:{meeting['title'][:30]}"
        emails = get_recent_emails(creds, query=search_query, max_results=5)
        
        # Extract context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            context_summary = loop.run_until_complete(
                extract_meeting_context(meeting, emails, doc_contents)
            )
            
            agenda = loop.run_until_complete(
                generate_structured_agenda(meeting, context_summary)
            )
        finally:
            loop.close()
        
        return jsonify({
            "success": True,
            "agenda": agenda,
            "meeting_title": meeting['title']
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Context Layer API",
        "version": "1.0.0"
    })

@app.route('/api/status', methods=['GET'])
def status():
    """Status check with dependencies"""
    status_info = {
        "dedalus": False,
        "google_credentials": False,
        "error": None
    }
    
    try:
        # Check Dedalus connection
        from dedalus_labs import AsyncDedalus
        status_info["dedalus"] = True
        
        # Check Google credentials
        if os.path.exists('credentials.json'):
            status_info["google_credentials"] = True
        
    except Exception as e:
        status_info["error"] = str(e)
    
    return jsonify({
        "success": True,
        "status": status_info
    })

if __name__ == '__main__':
    print("🚀 Context Layer API running on http://localhost:5000")
    print("📍 Endpoints:")
    print("   GET /api/health - Health check")
    print("   GET /api/status - Dependency status")
    print("   GET /api/meeting-context - Get meeting context")
    print("\n💡 Usage:")
    print("   curl http://localhost:5000/api/meeting-context")
    print("   curl http://localhost:5000/api/status")
    
    app.run(debug=True, port=5000)