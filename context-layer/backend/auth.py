# auth.py - Authentication and authorization middleware
from functools import wraps
from flask import request, jsonify, g
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request as GoogleRequest
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from datetime import datetime, timedelta
import os
import json

from backend.models import get_db_session, validate_api_key, get_user_by_email, create_user, get_user_by_google_id, User

# Google OAuth configuration
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/calendar.readonly',
    'https://www.googleapis.com/auth/documents.readonly',
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile',
    'openid'
]

# OAuth redirect URI (update based on environment)
REDIRECT_URI = os.getenv('OAUTH_REDIRECT_URI', 'http://localhost:5000/api/auth/callback')


def require_api_key(f):
    """Decorator to require API key authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Get API key from Authorization header
        auth_header = request.headers.get('Authorization', '')

        if not auth_header.startswith('Bearer '):
            return jsonify({
                'success': False,
                'error': 'Missing or invalid Authorization header. Format: Bearer <api_key>'
            }), 401

        api_key = auth_header[7:]  # Remove 'Bearer ' prefix

        # Import session here to avoid circular imports
        from vercel_api_v2 import SessionLocal
        session = SessionLocal()

        try:
            user, error = validate_api_key(session, api_key)

            if error:
                return jsonify({
                    'success': False,
                    'error': error
                }), 401

            # Store user in Flask's g object for use in route
            g.user = user
            g.db_session = session

            return f(*args, **kwargs)

        finally:
            session.close()

    return decorated_function


def require_user_auth(f):
    """Decorator to require user authentication (for frontend users)"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Get user token from Authorization header
        auth_header = request.headers.get('Authorization', '')

        if not auth_header.startswith('Bearer '):
            return jsonify({
                'success': False,
                'error': 'Missing or invalid Authorization header'
            }), 401

        user_token = auth_header[7:]

        # Import session here to avoid circular imports
        from vercel_api_v2 import SessionLocal
        session = SessionLocal()

        try:
            # Verify user token (implement JWT or session token validation)
            user = verify_user_token(session, user_token)

            if not user:
                return jsonify({
                    'success': False,
                    'error': 'Invalid or expired user token'
                }), 401

            # Store user in Flask's g object
            g.user = user
            g.db_session = session

            return f(*args, **kwargs)

        finally:
            session.close()

    return decorated_function


def verify_user_token(session, token):
    """Verify user token (simplified - implement JWT in production)"""
    # For now, use email as token (replace with JWT in production)
    return get_user_by_email(session, token)


def get_google_oauth_flow():
    """Create Google OAuth flow"""
    client_config = {
        "web": {
            "client_id": os.getenv('GOOGLE_CLIENT_ID'),
            "client_secret": os.getenv('GOOGLE_CLIENT_SECRET'),
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [REDIRECT_URI]
        }
    }

    flow = Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )

    return flow


def get_user_google_credentials(user):
    """Get Google credentials for a user"""
    if not user.google_access_token:
        return None

    creds = Credentials(
        token=user.google_access_token,
        refresh_token=user.google_refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.getenv('GOOGLE_CLIENT_ID'),
        client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
        scopes=SCOPES
    )

    # Refresh token if expired
    if user.is_token_expired() and user.google_refresh_token:
        try:
            creds.refresh(GoogleRequest())

            # Update user's tokens in database
            from vercel_api_v2 import SessionLocal
            session = SessionLocal()
            try:
                db_user = session.query(User).filter_by(id=user.id).first()
                db_user.google_access_token = creds.token
                db_user.google_token_expiry = creds.expiry
                session.commit()
            finally:
                session.close()

        except Exception as e:
            print(f"Error refreshing token: {e}")
            return None

    return creds


def create_or_update_user_from_google(session, google_user_info, credentials):
    """Create or update user from Google OAuth response"""
    import uuid

    google_id = google_user_info.get('id') or google_user_info.get('sub')
    email = google_user_info.get('email')
    name = google_user_info.get('name')
    picture = google_user_info.get('picture')

    # Check if user exists
    user = get_user_by_google_id(session, google_id)

    if not user:
        user = get_user_by_email(session, email)

    if user:
        # Update existing user
        user.google_id = google_id
        user.name = name
        user.profile_picture = picture
        user.google_access_token = credentials.token
        user.google_refresh_token = credentials.refresh_token
        user.google_token_expiry = credentials.expiry
        user.last_login = datetime.utcnow()
    else:
        # Create new user
        user = create_user(
            session,
            email=email,
            google_id=google_id,
            name=name,
            profile_picture=picture
        )
        user.google_access_token = credentials.token
        user.google_refresh_token = credentials.refresh_token
        user.google_token_expiry = credentials.expiry

    session.commit()
    return user


def get_google_user_info(credentials):
    """Fetch user info from Google"""
    try:
        service = build('oauth2', 'v2', credentials=credentials)
        user_info = service.userinfo().get().execute()
        return user_info
    except Exception as e:
        print(f"Error fetching user info: {e}")
        return None


# Simple session token generation (replace with JWT in production)
def generate_user_session_token(user):
    """Generate a simple session token (use JWT in production)"""
    import secrets
    # For demo purposes, return email as token
    # In production, use JWT with expiration
    return user.email


def check_rate_limit(api_key_obj):
    """Check if API key has exceeded rate limits"""
    from vercel_api_v2 import SessionLocal
    from models import APIUsageLog

    session = SessionLocal()
    try:
        now = datetime.utcnow()
        one_hour_ago = now - timedelta(hours=1)
        one_day_ago = now - timedelta(days=1)

        # Count requests in last hour
        hourly_count = session.query(APIUsageLog).filter(
            APIUsageLog.api_key_id == api_key_obj.id,
            APIUsageLog.timestamp >= one_hour_ago
        ).count()

        if hourly_count >= api_key_obj.rate_limit_per_hour:
            return False, f"Hourly rate limit exceeded ({api_key_obj.rate_limit_per_hour} requests/hour)"

        # Count requests in last day
        daily_count = session.query(APIUsageLog).filter(
            APIUsageLog.api_key_id == api_key_obj.id,
            APIUsageLog.timestamp >= one_day_ago
        ).count()

        if daily_count >= api_key_obj.rate_limit_per_day:
            return False, f"Daily rate limit exceeded ({api_key_obj.rate_limit_per_day} requests/day)"

        return True, None

    finally:
        session.close()


def log_api_usage(api_key_id, endpoint, method, status_code, response_time_ms=0):
    """Log API usage for analytics"""
    import uuid
    from vercel_api_v2 import SessionLocal
    from models import APIUsageLog

    session = SessionLocal()
    try:
        log = APIUsageLog(
            id=str(uuid.uuid4()),
            api_key_id=api_key_id,
            endpoint=endpoint,
            method=method,
            status_code=status_code,
            response_time_ms=response_time_ms,
            ip_address=request.remote_addr if request else None,
            user_agent=request.headers.get('User-Agent', '')[:500] if request else None
        )
        session.add(log)
        session.commit()
    finally:
        session.close()
