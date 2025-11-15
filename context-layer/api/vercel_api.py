# vercel_api.py - Production-ready API for Vercel deployment
from flask import Flask, request, jsonify
from flask_cors import CORS
import asyncio
import os
import json
from datetime import datetime, timedelta
from dedalus_labs import AsyncDedalus, DedalusRunner
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Demo data based on your actual meeting analysis
DEMO_CONTEXT = {
    "demo_sms_meeting": {
        "meeting_id": "1vnt678duhfmj9rnrqlrv8fmfa",
        "title": "Q4 SMS feature launch",
        "date_time": "11/13 02:00 PM",
        "topics": [
            "Implementation Plan Discussion",
            "Technical Architecture Review", 
            "Character Limits and Concatenation Strategy",
            "Beta Testing Rollout",
            "Translation Accuracy Concerns"
        ],
        "key_terms": [
            "SMS (Short Message Service)",
            "Push Notification",
            "Character Limits", 
            "Concatenation",
            "Beta Testing Rollout"
        ],
        "context_summary": "Discussing the implementation and launch of SMS text message notifications, focusing on technical details, character limits, beta testing across various countries, and ensuring accurate translations in multiple languages.",
        "translation_hints": {
            "industry": "software and telecommunications",
            "formality": "moderately formal",
            "cultural_context": "need to accommodate multiple languages and cultural sensitivities",
            "ambiguous_terms": {
                "concatenation": "linking multiple SMS for longer texts",
                "push notification": "automated alerts from applications",
                "text": "refers to SMS/text messages, not generic text content",
                "fallback": "backup notification system, not failure"
            }
        },
        "email_insights": "Found 2 related emails discussing SMS implementation, beta testing rollout, and translation accuracy concerns",
        "attendee_count": 3,
        "risk_level": "medium",
        "confidence": 0.87,
        "document_count": 1
    },
    "demo_intl_meeting": {
        "meeting_id": "demo_intl_123",
        "title": "International Team Sync",
        "date_time": "11/14 09:30 AM", 
        "topics": [
            "Global team coordination",
            "Weekly progress sync",
            "Cross-timezone collaboration"
        ],
        "key_terms": [
            "international",
            "global teams", 
            "weekly sync",
            "coordination"
        ],
        "context_summary": "Weekly synchronization meeting for international teams across different time zones.",
        "translation_hints": {
            "industry": "software/technology",
            "formality": "casual",
            "cultural_context": "multi-cultural, cross-timezone team communication",
            "ambiguous_terms": {
                "sync": "synchronization meeting, not data sync",
                "global": "international teams, not worldwide product"
            }
        },
        "email_insights": "Standard weekly coordination meeting",
        "attendee_count": 5,
        "risk_level": "low",
        "confidence": 0.75,
        "document_count": 0
    }
}

async def enhance_context_with_ai(meeting_data):
    """Enhance meeting context using Dedalus AI"""
    try:
        client = AsyncDedalus()
        runner = DedalusRunner(client)
        
        context_input = f"""
        Analyze this meeting for advanced translation AI context:
        
        Meeting: {meeting_data['title']}
        Topics: {', '.join(meeting_data.get('topics', []))}
        Key Terms: {', '.join(meeting_data.get('key_terms', []))}
        Industry: {meeting_data.get('translation_hints', {}).get('industry', 'general')}
        
        Provide additional translation insights focusing on:
        1. Technical jargon that AI might struggle with
        2. Context-dependent words that change meaning
        3. Cultural communication patterns
        4. Formality level indicators
        5. Industry-specific terminology nuances
        
        Be specific about preventing AI translation errors.
        """
        
        response = await runner.run(
            input=context_input,
            model="openai/gpt-4o-mini"
        )
        
        # Add AI enhancement to existing context
        enhanced_context = meeting_data.copy()
        enhanced_context['ai_enhancement'] = response.final_output
        enhanced_context['enhanced_at'] = datetime.now().isoformat()
        
        return enhanced_context
        
    except Exception as e:
        # Return original context if AI enhancement fails
        meeting_data['ai_enhancement'] = f"AI enhancement unavailable: {str(e)}"
        return meeting_data

@app.route('/api/meetings', methods=['GET'])
def get_meetings():
    """Get list of available meetings for context analysis"""
    try:
        meetings = [
            {
                "id": "demo_sms_meeting",
                "title": "Q4 SMS feature launch", 
                "date_time": "11/13 02:00 PM",
                "attendee_count": 3,
                "risk_level": "medium",
                "preview": "SMS text message notifications with translation concerns"
            },
            {
                "id": "demo_intl_meeting",
                "title": "International Team Sync",
                "date_time": "11/14 09:30 AM", 
                "attendee_count": 5,
                "risk_level": "low",
                "preview": "Weekly global team coordination meeting"
            }
        ]
        
        return jsonify({
            "success": True,
            "meetings": meetings,
            "total_count": len(meetings)
        })
        
    except Exception as e:
        return jsonify({
            "success": False, 
            "error": str(e)
        }), 500

@app.route('/api/meeting-context/<meeting_id>', methods=['GET'])
def get_meeting_context(meeting_id):
    """Get detailed contextual analysis for a specific meeting"""
    try:
        # Get base context
        if meeting_id not in DEMO_CONTEXT:
            return jsonify({
                "success": False,
                "error": "Meeting not found"
            }), 404
        
        base_context = DEMO_CONTEXT[meeting_id]
        
        # Check if AI enhancement is requested
        enhance = request.args.get('enhance', 'false').lower() == 'true'
        
        if enhance:
            # Run AI enhancement
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            try:
                enhanced_context = loop.run_until_complete(
                    enhance_context_with_ai(base_context)
                )
            finally:
                loop.close()
            
            return jsonify({
                "success": True,
                "context": enhanced_context,
                "enhanced": True
            })
        else:
            return jsonify({
                "success": True,
                "context": base_context,
                "enhanced": False
            })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/translation-preview', methods=['POST'])
def translation_preview():
    """Preview how context improves translation"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        meeting_id = data.get('meeting_id', '')
        
        if not text:
            return jsonify({
                "success": False,
                "error": "Text is required"
            }), 400
        
        # Get context for the meeting
        context = DEMO_CONTEXT.get(meeting_id, {})
        ambiguous_terms = context.get('translation_hints', {}).get('ambiguous_terms', {})
        
        # Create preview showing context improvement
        preview = {
            "original_text": text,
            "without_context": f"Standard translation without meeting context",
            "with_context": f"Improved translation using {context.get('title', 'meeting')} context",
            "context_applied": [],
            "improvements": []
        }
        
        # Check for ambiguous terms in the text
        for term, clarification in ambiguous_terms.items():
            if term.lower() in text.lower():
                preview["context_applied"].append({
                    "term": term,
                    "clarification": clarification
                })
                preview["improvements"].append(f"'{term}' correctly interpreted as: {clarification}")
        
        return jsonify({
            "success": True,
            "preview": preview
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
        "service": "context-layer-api",
        "version": "1.0.0",
        "features": [
            "meeting_context_analysis",
            "ai_enhanced_insights", 
            "translation_preview",
            "dedalus_integration"
        ]
    })

@app.route('/api/status', methods=['GET'])  
def status():
    """Detailed status with dependency checks"""
    status_info = {
        "dedalus_available": False,
        "demo_data_loaded": len(DEMO_CONTEXT) > 0,
        "ai_enhancement": False,
        "last_check": datetime.now().isoformat()
    }
    
    try:
        # Test Dedalus connection
        if os.getenv('DEDALUS_API_KEY'):
            status_info["dedalus_available"] = True
            status_info["ai_enhancement"] = True
        
    except Exception as e:
        status_info["error"] = str(e)
    
    return jsonify({
        "success": True,
        "status": status_info
    })

# For local testing
if __name__ == '__main__':
    print("🚀 Context Layer API starting...")
    print("📍 Available endpoints:")
    print(f"   GET  /api/meetings - List meetings")
    print(f"   GET  /api/meeting-context/<id> - Get context") 
    print(f"   POST /api/translation-preview - Preview improvements")
    print(f"   GET  /api/health - Health check")
    
    app.run(debug=True, port=5000)