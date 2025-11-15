# vercel_api_v2.py - Multi-user API with OAuth and API key support
from flask import Flask, request, jsonify, g, redirect, session as flask_session
from flask_cors import CORS
import asyncio
import os
import sys
import json
import uuid
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Import models and auth
from backend.models import init_db, User, DeveloperAPIKey, Meeting, create_api_key, get_api_key
from backend.auth import (
    require_api_key, require_user_auth, get_google_oauth_flow,
    create_or_update_user_from_google, get_google_user_info,
    generate_user_session_token, get_user_google_credentials
)
from backend.user_context_extractor import (
    get_user_upcoming_meetings, process_user_meeting,
    extract_meeting_context_with_ai
)

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
CORS(app, supports_credentials=True)

# Initialize database
try:
    engine, SessionLocal = init_db()
    print("[OK] Database initialized successfully")
except Exception as e:
    print(f"[WARNING] Database initialization failed: {e}")
    print("[WARNING] API will run in demo mode without database")
    SessionLocal = None


# =====================================================
# AUTHENTICATION ENDPOINTS
# =====================================================

@app.route('/api/auth/google', methods=['GET'])
def auth_google():
    """Initiate Google OAuth flow"""
    try:
        flow = get_google_oauth_flow()
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'  # Force consent to get refresh token
        )

        # Store state in session for verification
        flask_session['oauth_state'] = state

        return jsonify({
            'success': True,
            'authorization_url': authorization_url
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/auth/callback', methods=['GET'])
def auth_callback():
    """Handle Google OAuth callback"""
    try:
        # Verify state
        state = flask_session.get('oauth_state')
        if not state:
            return jsonify({
                'success': False,
                'error': 'Invalid OAuth state'
            }), 400

        # Exchange authorization code for credentials
        flow = get_google_oauth_flow()
        flow.fetch_token(authorization_response=request.url)

        credentials = flow.credentials

        # Get user info from Google
        user_info = get_google_user_info(credentials)

        if not user_info:
            return jsonify({
                'success': False,
                'error': 'Failed to fetch user info from Google'
            }), 500

        # Create or update user in database
        session = SessionLocal()
        try:
            user = create_or_update_user_from_google(session, user_info, credentials)

            # Generate session token
            token = generate_user_session_token(user)

            return jsonify({
                'success': True,
                'user': user.to_dict(),
                'token': token,
                'message': 'Successfully authenticated with Google'
            })

        finally:
            session.close()

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/auth/status', methods=['GET'])
@require_user_auth
def auth_status():
    """Check authentication status"""
    return jsonify({
        'success': True,
        'authenticated': True,
        'user': g.user.to_dict()
    })


# =====================================================
# USER MEETING ENDPOINTS (requires user authentication)
# =====================================================

@app.route('/api/user/meetings', methods=['GET'])
@require_user_auth
def get_user_meetings():
    """Get user's upcoming meetings"""
    try:
        num_meetings = request.args.get('limit', 10, type=int)

        # Fetch meetings from Google Calendar
        meetings = get_user_upcoming_meetings(g.user, num_meetings=num_meetings)

        # Format response
        formatted_meetings = []
        for meeting in meetings:
            formatted_meetings.append({
                'id': meeting['id'],
                'title': meeting['title'],
                'date_time': meeting.get('start', ''),
                'attendee_count': len(meeting.get('attendees', [])),
                'has_documents': len(meeting.get('attachments', [])) > 0,
                'preview': meeting.get('description', '')[:100]
            })

        return jsonify({
            'success': True,
            'meetings': formatted_meetings,
            'total_count': len(formatted_meetings)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/user/meeting-context/<meeting_id>', methods=['GET'])
@require_user_auth
def get_user_meeting_context(meeting_id):
    """Get detailed context for a user's meeting"""
    try:
        # Check if we have cached context in database
        session = g.db_session
        cached_meeting = session.query(Meeting).filter_by(
            user_id=g.user.id,
            google_event_id=meeting_id
        ).first()

        # If cached and not expired, return it
        if cached_meeting and not cached_meeting.is_cache_expired():
            return jsonify({
                'success': True,
                'context': cached_meeting.to_dict(),
                'cached': True
            })

        # Otherwise, fetch fresh context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            context = loop.run_until_complete(
                process_user_meeting(g.user, meeting_id)
            )
        finally:
            loop.close()

        # Cache the context in database
        if cached_meeting:
            # Update existing
            cached_meeting.title = context.get('title')
            cached_meeting.date_time = datetime.fromisoformat(context.get('date_time', '').replace('Z', '+00:00')) if context.get('date_time') else None
            cached_meeting.topics = context.get('topics')
            cached_meeting.key_terms = context.get('key_terms')
            cached_meeting.context_summary = context.get('context_summary')
            cached_meeting.translation_hints = context.get('translation_hints')
            cached_meeting.email_insights = context.get('email_insights')
            cached_meeting.attendee_count = context.get('attendee_count', 0)
            cached_meeting.risk_level = context.get('risk_level')
            cached_meeting.confidence = int(context.get('confidence', 0.7) * 100)
            cached_meeting.document_count = context.get('document_count', 0)
            cached_meeting.updated_at = datetime.utcnow()
            cached_meeting.cache_expires_at = datetime.utcnow() + timedelta(hours=24)
        else:
            # Create new
            new_meeting = Meeting(
                id=str(uuid.uuid4()),
                user_id=g.user.id,
                google_event_id=meeting_id,
                title=context.get('title'),
                date_time=datetime.fromisoformat(context.get('date_time', '').replace('Z', '+00:00')) if context.get('date_time') else None,
                topics=context.get('topics'),
                key_terms=context.get('key_terms'),
                context_summary=context.get('context_summary'),
                translation_hints=context.get('translation_hints'),
                email_insights=context.get('email_insights'),
                attendee_count=context.get('attendee_count', 0),
                risk_level=context.get('risk_level'),
                confidence=int(context.get('confidence', 0.7) * 100),
                document_count=context.get('document_count', 0),
                cache_expires_at=datetime.utcnow() + timedelta(hours=24)
            )
            session.add(new_meeting)

        session.commit()

        return jsonify({
            'success': True,
            'context': context,
            'cached': False
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =====================================================
# DEVELOPER API ENDPOINTS (requires API key)
# =====================================================

@app.route('/api/meetings', methods=['GET'])
@require_api_key
def api_get_meetings():
    """Get meetings for API key owner (third-party developers)"""
    try:
        num_meetings = request.args.get('limit', 10, type=int)

        # g.user is set by require_api_key decorator
        meetings = get_user_upcoming_meetings(g.user, num_meetings=num_meetings)

        # Format response
        formatted_meetings = []
        for meeting in meetings:
            formatted_meetings.append({
                'id': meeting['id'],
                'title': meeting['title'],
                'date_time': meeting.get('start', ''),
                'attendee_count': len(meeting.get('attendees', [])),
                'risk_level': 'medium',  # Calculate based on complexity
                'preview': meeting.get('description', '')[:100]
            })

        return jsonify({
            'success': True,
            'meetings': formatted_meetings,
            'total_count': len(formatted_meetings)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/meeting-context/<meeting_id>', methods=['GET'])
@require_api_key
def api_get_meeting_context(meeting_id):
    """Get meeting context via API key (for third-party developers)"""
    try:
        enhance = request.args.get('enhance', 'false').lower() == 'true'

        # Check cache first
        session = g.db_session
        cached_meeting = session.query(Meeting).filter_by(
            user_id=g.user.id,
            google_event_id=meeting_id
        ).first()

        if cached_meeting and not cached_meeting.is_cache_expired():
            return jsonify({
                'success': True,
                'context': cached_meeting.to_dict(),
                'enhanced': cached_meeting.ai_enhanced
            })

        # Fetch fresh context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            context = loop.run_until_complete(
                process_user_meeting(g.user, meeting_id)
            )
        finally:
            loop.close()

        # Cache it
        if cached_meeting:
            cached_meeting.title = context.get('title')
            cached_meeting.topics = context.get('topics')
            cached_meeting.key_terms = context.get('key_terms')
            cached_meeting.context_summary = context.get('context_summary')
            cached_meeting.translation_hints = context.get('translation_hints')
            cached_meeting.email_insights = context.get('email_insights')
            cached_meeting.updated_at = datetime.utcnow()
            cached_meeting.cache_expires_at = datetime.utcnow() + timedelta(hours=24)
        else:
            new_meeting = Meeting(
                id=str(uuid.uuid4()),
                user_id=g.user.id,
                google_event_id=meeting_id,
                title=context.get('title'),
                topics=context.get('topics'),
                key_terms=context.get('key_terms'),
                context_summary=context.get('context_summary'),
                translation_hints=context.get('translation_hints'),
                email_insights=context.get('email_insights'),
                attendee_count=context.get('attendee_count', 0),
                cache_expires_at=datetime.utcnow() + timedelta(hours=24)
            )
            session.add(new_meeting)

        session.commit()

        return jsonify({
            'success': True,
            'context': context,
            'enhanced': False
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =====================================================
# DEVELOPER API KEY MANAGEMENT
# =====================================================

@app.route('/api/developer/request-key', methods=['POST'])
@require_user_auth
def request_api_key():
    """Request an API key (requires admin approval)"""
    try:
        data = request.get_json()

        developer_email = data.get('developer_email')
        app_name = data.get('app_name')
        app_description = data.get('app_description')

        if not developer_email or not app_name:
            return jsonify({
                'success': False,
                'error': 'developer_email and app_name are required'
            }), 400

        # Create API key
        session = g.db_session
        api_key_obj = create_api_key(
            session,
            user_id=g.user.id,
            developer_email=developer_email,
            app_name=app_name,
            app_description=app_description
        )

        return jsonify({
            'success': True,
            'message': 'API key created. Pending admin approval.',
            'api_key': api_key_obj.to_dict(include_key=True),
            'note': 'Save this API key securely. It will not be shown again.'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/developer/my-keys', methods=['GET'])
@require_user_auth
def get_my_api_keys():
    """Get all API keys for current user"""
    try:
        session = g.db_session

        keys = session.query(DeveloperAPIKey).filter_by(
            user_id=g.user.id
        ).all()

        return jsonify({
            'success': True,
            'api_keys': [key.to_dict(include_key=False) for key in keys]
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =====================================================
# ADMIN ENDPOINTS (for managing API keys)
# =====================================================

@app.route('/api/admin/approve-key/<key_id>', methods=['POST'])
def admin_approve_key(key_id):
    """Approve an API key (admin only - add proper auth in production)"""
    try:
        admin_secret = request.headers.get('X-Admin-Secret')

        # Simple admin auth (replace with proper auth in production)
        if admin_secret != os.getenv('ADMIN_SECRET'):
            return jsonify({
                'success': False,
                'error': 'Unauthorized'
            }), 401

        session = SessionLocal()
        try:
            api_key = session.query(DeveloperAPIKey).filter_by(id=key_id).first()

            if not api_key:
                return jsonify({
                    'success': False,
                    'error': 'API key not found'
                }), 404

            api_key.is_active = True
            api_key.approved_by_admin = True
            session.commit()

            return jsonify({
                'success': True,
                'message': 'API key approved',
                'api_key': api_key.to_dict()
            })

        finally:
            session.close()

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/admin/pending-keys', methods=['GET'])
def admin_pending_keys():
    """Get all pending API key requests (admin only)"""
    try:
        admin_secret = request.headers.get('X-Admin-Secret')

        if admin_secret != os.getenv('ADMIN_SECRET'):
            return jsonify({
                'success': False,
                'error': 'Unauthorized'
            }), 401

        session = SessionLocal()
        try:
            pending_keys = session.query(DeveloperAPIKey).filter_by(
                approved_by_admin=False
            ).all()

            return jsonify({
                'success': True,
                'pending_keys': [key.to_dict() for key in pending_keys]
            })

        finally:
            session.close()

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =====================================================
# UTILITY ENDPOINTS
# =====================================================

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'context-layer-api-v2',
        'version': '2.0.0',
        'features': [
            'multi_user_support',
            'oauth_authentication',
            'api_key_support',
            'meeting_context_analysis',
            'smart_email_search',
            'context_caching'
        ],
        'database': 'connected' if SessionLocal else 'unavailable'
    })


@app.route('/api/docs', methods=['GET'])
def api_docs():
    """API documentation"""
    docs = {
        'version': '2.0.0',
        'authentication': {
            'user_auth': {
                'description': 'For frontend users accessing their own data',
                'flow': [
                    'GET /api/auth/google - Get Google OAuth URL',
                    'User authorizes on Google',
                    'GET /api/auth/callback - Receive token',
                    'Use token in Authorization: Bearer <token> header'
                ]
            },
            'api_key': {
                'description': 'For third-party developers integrating the API',
                'flow': [
                    'Authenticate as user first',
                    'POST /api/developer/request-key - Request API key',
                    'Admin approves key',
                    'Use API key in Authorization: Bearer <api_key> header'
                ]
            }
        },
        'endpoints': {
            'user_endpoints': [
                'GET /api/user/meetings - Get your meetings',
                'GET /api/user/meeting-context/<id> - Get meeting context'
            ],
            'developer_endpoints': [
                'GET /api/meetings - Get meetings (via API key)',
                'GET /api/meeting-context/<id> - Get context (via API key)'
            ],
            'auth_endpoints': [
                'GET /api/auth/google - Initiate OAuth',
                'GET /api/auth/callback - OAuth callback',
                'GET /api/auth/status - Check auth status'
            ],
            'developer_management': [
                'POST /api/developer/request-key - Request API key',
                'GET /api/developer/my-keys - List your API keys'
            ]
        },
        'examples': {
            'get_meetings': {
                'endpoint': 'GET /api/meetings?limit=10',
                'headers': {
                    'Authorization': 'Bearer ctxl_your_api_key_here'
                }
            },
            'get_context': {
                'endpoint': 'GET /api/meeting-context/meeting_id_here',
                'headers': {
                    'Authorization': 'Bearer ctxl_your_api_key_here'
                }
            }
        }
    }

    return jsonify(docs)


# For local testing
if __name__ == '__main__':
    print("=" * 60)
    print("Context Layer API V2 - Multi-User Edition")
    print("=" * 60)
    print("\nAvailable endpoints:")
    print("   GET  /api/auth/google - Start OAuth")
    print("   GET  /api/user/meetings - Get user meetings")
    print("   GET  /api/user/meeting-context/<id> - Get context")
    print("   GET  /api/meetings - Get meetings (API key)")
    print("   GET  /api/meeting-context/<id> - Get context (API key)")
    print("   POST /api/developer/request-key - Request API key")
    print("   GET  /api/docs - Full API documentation")
    print("   GET  /api/health - Health check")
    print("=" * 60)
    print("\nDatabase:", "Connected" if SessionLocal else "Not configured")
    print("Server starting on http://localhost:5000")
    print("Test UI available at: http://localhost:5000/ui/ (if deployed)")
    print("\n")

    app.run(debug=True, port=5000)
