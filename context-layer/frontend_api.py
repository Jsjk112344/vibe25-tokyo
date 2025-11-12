# frontend_api.py - Enhanced API for Speech-to-Text Frontend Integration
from flask import Flask, request, jsonify
from flask_cors import CORS
import asyncio
import os
import json
from datetime import datetime, timedelta
from meeting_selector import (
    get_google_credentials,
    list_upcoming_meetings,
    extract_all_document_links,
    get_document_content,
    get_smart_related_emails,
    process_selected_meeting
)

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

@app.route('/api/meetings', methods=['GET'])
def get_meetings_list():
    """
    Get list of upcoming meetings for frontend selection
    Returns: List of meetings with basic info for UI display
    """
    try:
        if not os.path.exists('credentials.json'):
            return jsonify({
                "success": False,
                "error": "Google API not configured",
                "meetings": []
            }), 500
        
        # Get credentials and fetch meetings
        creds = get_google_credentials()
        meetings = list_upcoming_meetings(creds, days_ahead=14, max_results=10)
        
        # Format meetings for frontend display
        formatted_meetings = []
        for meeting in meetings:
            formatted_meetings.append({
                "id": meeting['id'],
                "title": meeting['title'],
                "date_time": meeting['formatted_time'],
                "attendee_count": len(meeting['attendees']),
                "has_description": bool(meeting['description']),
                "has_attachments": len(meeting.get('attachments', [])) > 0,
                "preview": meeting['description'][:100] + "..." if len(meeting['description']) > 100 else meeting['description']
            })
        
        return jsonify({
            "success": True,
            "meetings": formatted_meetings,
            "count": len(formatted_meetings)
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "meetings": []
        }), 500

@app.route('/api/context/<meeting_id>', methods=['GET'])
def get_meeting_context(meeting_id):
    """
    Get full context for a specific meeting
    This is what the frontend calls when user clicks on meeting
    """
    try:
        if not os.path.exists('credentials.json'):
            return jsonify({
                "success": False,
                "error": "Google API not configured"
            }), 500
        
        # Get credentials and fetch meetings
        creds = get_google_credentials()
        meetings = list_upcoming_meetings(creds, days_ahead=14, max_results=15)
        
        # Find the selected meeting
        selected_meeting = None
        for meeting in meetings:
            if meeting['id'] == meeting_id:
                selected_meeting = meeting
                break
        
        if not selected_meeting:
            return jsonify({
                "success": False,
                "error": "Meeting not found"
            }), 404
        
        # Process the meeting with full context extraction
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            # Get documents
            documents = extract_all_document_links(selected_meeting)
            doc_contents = ""
            document_list = []
            
            for doc_url in documents:
                doc_id = doc_url.split('/d/')[1].split('/')[0] if '/d/' in doc_url else None
                if doc_id:
                    content = get_document_content(creds, doc_id)
                    if content:
                        doc_contents += f"\n\nDocument: {doc_url}\n{content}\n"
                        document_list.append({
                            "url": doc_url,
                            "id": doc_id,
                            "content_length": len(content),
                            "preview": content[:200] + "..." if len(content) > 200 else content
                        })
            
            # Get emails with AI-powered search
            emails = loop.run_until_complete(
                get_smart_related_emails(creds, selected_meeting, doc_contents, max_results=15)
            )
            
            # Process with AI for context extraction
            agenda = loop.run_until_complete(
                process_selected_meeting(selected_meeting, emails, doc_contents)
            )
            
            # Format response for frontend
            context_response = {
                "success": True,
                "meeting": {
                    "id": selected_meeting['id'],
                    "title": selected_meeting['title'],
                    "date_time": selected_meeting['formatted_time'],
                    "description": selected_meeting['description'],
                    "location": selected_meeting['location'],
                    "attendees": selected_meeting['attendees']
                },
                "context": agenda,
                "sources": {
                    "emails": {
                        "count": len(emails),
                        "samples": [
                            {
                                "subject": email['subject'],
                                "from": email['from'],
                                "preview": email['body'][:150] + "..." if len(email['body']) > 150 else email['body']
                            } for email in emails[:3]  # Show first 3 emails
                        ]
                    },
                    "documents": {
                        "count": len(document_list),
                        "list": document_list
                    }
                },
                "translation_insights": {
                    "ambiguous_terms": agenda.get('translation_hints', {}).get('ambiguous_terms', {}),
                    "industry_context": agenda.get('translation_hints', {}).get('industry', 'general'),
                    "formality_level": agenda.get('translation_hints', {}).get('formality', 'professional'),
                    "cultural_context": agenda.get('translation_hints', {}).get('cultural_context', '')
                }
            }
            
            return jsonify(context_response)
            
        finally:
            loop.close()
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/demo-context', methods=['GET'])
def get_demo_context():
    """
    Demo endpoint that returns sample context data when Google API isn't available
    Perfect for testing the frontend integration
    """
    demo_context = {
        "success": True,
        "meeting": {
            "id": "demo_123",
            "title": "Q4 SMS Feature Launch",
            "date_time": "11/13 02:00 PM",
            "description": "Discuss implementation plan for SMS text message notifications with push notification fallback.",
            "location": "Conference Room A",
            "attendees": ["developer@company.com", "product@company.com", "design@company.com"]
        },
        "context": {
            "meeting_id": "demo_123",
            "title": "Q4 SMS Feature Launch",
            "topics": [
                "SMS implementation strategy",
                "Text message notifications",
                "Push notification fallback",
                "Character limits and concatenation",
                "Beta testing rollout",
                "Translation accuracy concerns"
            ],
            "key_terms": [
                "SMS",
                "text message",
                "push notification",
                "character limits",
                "concatenation",
                "beta testing"
            ],
            "context_summary": "Technical discussion about implementing SMS text messaging feature with international rollout considerations and translation accuracy requirements.",
            "translation_hints": {
                "industry": "software/mobile applications",
                "formality": "professional",
                "cultural_context": "multinational rollout (US, Spain, France, Mexico)",
                "ambiguous_terms": {
                    "text": "Refers to 'text message/SMS', not generic text content",
                    "push": "Push notification from mobile app, not physical pushing",
                    "concatenation": "Linking multiple SMS messages for longer content"
                }
            }
        },
        "sources": {
            "emails": {
                "count": 8,
                "samples": [
                    {
                        "subject": "SMS Feature Requirements Update",
                        "from": "product@company.com",
                        "preview": "We need to finalize the character limits for SMS messages across different regions. Spain and Mexico have different carrier limitations..."
                    },
                    {
                        "subject": "Translation Accuracy Concerns - SMS Project",
                        "from": "localization@company.com", 
                        "preview": "I've noticed some issues with how 'text' is being translated in different contexts. In Spanish, it could mean 'texto' or 'mensaje de texto'..."
                    },
                    {
                        "subject": "Beta Testing Timeline - Q4 SMS Launch",
                        "from": "qa@company.com",
                        "preview": "The beta testing schedule for SMS notifications needs to account for timezone differences and local carrier restrictions..."
                    }
                ]
            },
            "documents": {
                "count": 2,
                "list": [
                    {
                        "url": "https://docs.google.com/document/d/1aDPKgzRKUmGSpi...",
                        "id": "1aDPKgzRKUmGSpi",
                        "content_length": 2543,
                        "preview": "SMS Feature Specification: This document outlines the technical requirements for implementing SMS text message notifications across our mobile platform..."
                    },
                    {
                        "url": "https://docs.google.com/document/d/2bCQLhsRLVnHTqj...",
                        "id": "2bCQLhsRLVnHTqj", 
                        "content_length": 1876,
                        "preview": "International Rollout Plan: Beta testing strategy for SMS feature deployment across US, Spain, France, and Mexico markets..."
                    }
                ]
            }
        },
        "translation_insights": {
            "ambiguous_terms": {
                "text": "Refers to 'text message/SMS', not generic text content",
                "push": "Push notification from mobile app, not physical pushing",
                "concatenation": "Linking multiple SMS messages for longer content"
            },
            "industry_context": "software/mobile applications",
            "formality_level": "professional",
            "cultural_context": "multinational rollout (US, Spain, France, Mexico)"
        }
    }
    
    return jsonify(demo_context)

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Context Layer API for Speech-to-Text Frontend",
        "version": "2.0.0",
        "google_api_configured": os.path.exists('credentials.json'),
        "endpoints": [
            "GET /api/meetings - List available meetings",
            "GET /api/context/<meeting_id> - Get full context for meeting",
            "GET /api/demo-context - Demo context data",
            "GET /api/health - This endpoint"
        ]
    })

if __name__ == '__main__':
    print("🚀 Context Layer API for Speech-to-Text Frontend")
    print("=" * 60)
    print("🌐 Running on http://localhost:5001")
    print("📍 Frontend Integration Endpoints:")
    print("   GET /api/meetings           - List meetings for selection")
    print("   GET /api/context/<id>       - Get context for specific meeting")
    print("   GET /api/demo-context       - Demo data for testing")
    print("   GET /api/health             - Health check")
    print()
    print("💡 Frontend Integration Steps:")
    print("1. Call /api/meetings to populate meeting selector")
    print("2. When user clicks meeting, call /api/context/<meeting_id>")
    print("3. Update 'Contextual Layer' with returned translation insights")
    print("4. Use translation_insights in speech-to-text processing")
    print()
    print("🧪 Test with: curl http://localhost:5001/api/demo-context")
    print("=" * 60)
    
    app.run(debug=True, port=5001, host='0.0.0.0')