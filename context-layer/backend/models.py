# models.py - Database models for multi-user support
from sqlalchemy import create_engine, Column, String, DateTime, Boolean, Integer, JSON, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime, timedelta
import secrets
import os

Base = declarative_base()

class User(Base):
    """User model for storing OAuth credentials and user info"""
    __tablename__ = 'users'

    id = Column(String(36), primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    google_id = Column(String(255), unique=True, index=True)

    # OAuth tokens (encrypted in production)
    google_access_token = Column(Text)
    google_refresh_token = Column(Text)
    google_token_expiry = Column(DateTime)

    # User metadata
    name = Column(String(255))
    profile_picture = Column(String(500))
    is_active = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime)

    # Relationships
    api_keys = relationship('DeveloperAPIKey', back_populates='user', cascade='all, delete-orphan')
    meetings = relationship('Meeting', back_populates='user', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<User {self.email}>"

    def is_token_expired(self):
        """Check if Google token is expired"""
        if not self.google_token_expiry:
            return True
        return datetime.utcnow() >= self.google_token_expiry

    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'profile_picture': self.profile_picture,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }


class DeveloperAPIKey(Base):
    """API Keys for third-party developers"""
    __tablename__ = 'developer_api_keys'

    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey('users.id'), nullable=False)

    # API Key (hashed in production)
    api_key = Column(String(255), unique=True, nullable=False, index=True)
    api_key_prefix = Column(String(10))  # First 8 chars for identification

    # Developer info
    developer_email = Column(String(255), nullable=False)
    app_name = Column(String(255))
    app_description = Column(Text)

    # Access control
    is_active = Column(Boolean, default=False)  # Requires manual approval
    approved_by_admin = Column(Boolean, default=False)

    # Usage tracking
    total_requests = Column(Integer, default=0)
    last_used_at = Column(DateTime)

    # Rate limiting
    rate_limit_per_hour = Column(Integer, default=100)
    rate_limit_per_day = Column(Integer, default=1000)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)  # Optional expiration

    # Relationships
    user = relationship('User', back_populates='api_keys')

    def __repr__(self):
        return f"<DeveloperAPIKey {self.api_key_prefix}... for {self.developer_email}>"

    @staticmethod
    def generate_api_key():
        """Generate a secure API key"""
        return f"ctxl_{secrets.token_urlsafe(32)}"

    def is_expired(self):
        """Check if API key is expired"""
        if not self.expires_at:
            return False
        return datetime.utcnow() >= self.expires_at

    def to_dict(self, include_key=False):
        """Convert API key to dictionary"""
        data = {
            'id': self.id,
            'api_key_prefix': self.api_key_prefix,
            'developer_email': self.developer_email,
            'app_name': self.app_name,
            'is_active': self.is_active,
            'approved_by_admin': self.approved_by_admin,
            'total_requests': self.total_requests,
            'last_used_at': self.last_used_at.isoformat() if self.last_used_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None
        }
        if include_key:
            data['api_key'] = self.api_key
        return data


class Meeting(Base):
    """Meeting context cache for faster retrieval"""
    __tablename__ = 'meetings'

    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey('users.id'), nullable=False)

    # Meeting metadata
    google_event_id = Column(String(255), index=True)
    title = Column(String(500))
    date_time = Column(DateTime)

    # Context data (stored as JSON)
    topics = Column(JSON)
    key_terms = Column(JSON)
    context_summary = Column(Text)
    translation_hints = Column(JSON)
    email_insights = Column(Text)

    # Meeting details
    attendee_count = Column(Integer, default=0)
    risk_level = Column(String(20))  # low, medium, high
    confidence = Column(Integer)  # 0-100
    document_count = Column(Integer, default=0)

    # AI enhancement
    ai_enhanced = Column(Boolean, default=False)
    ai_enhancement = Column(Text)

    # Cache control
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    cache_expires_at = Column(DateTime)  # Re-fetch after expiry

    # Relationships
    user = relationship('User', back_populates='meetings')

    def __repr__(self):
        return f"<Meeting {self.title} for user {self.user_id}>"

    def is_cache_expired(self):
        """Check if cached meeting data needs refresh"""
        if not self.cache_expires_at:
            return False
        return datetime.utcnow() >= self.cache_expires_at

    def to_dict(self):
        """Convert meeting to dictionary"""
        return {
            'meeting_id': self.id,
            'google_event_id': self.google_event_id,
            'title': self.title,
            'date_time': self.date_time.isoformat() if self.date_time else None,
            'topics': self.topics or [],
            'key_terms': self.key_terms or [],
            'context_summary': self.context_summary,
            'translation_hints': self.translation_hints or {},
            'email_insights': self.email_insights,
            'attendee_count': self.attendee_count,
            'risk_level': self.risk_level,
            'confidence': self.confidence,
            'document_count': self.document_count,
            'ai_enhanced': self.ai_enhanced,
            'ai_enhancement': self.ai_enhancement
        }


class APIUsageLog(Base):
    """Track API usage for analytics and rate limiting"""
    __tablename__ = 'api_usage_logs'

    id = Column(String(36), primary_key=True)
    api_key_id = Column(String(36), ForeignKey('developer_api_keys.id'))

    # Request details
    endpoint = Column(String(255))
    method = Column(String(10))
    status_code = Column(Integer)

    # Timing
    response_time_ms = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Optional metadata
    ip_address = Column(String(45))
    user_agent = Column(String(500))

    def __repr__(self):
        return f"<APIUsageLog {self.endpoint} at {self.timestamp}>"


# Database initialization
def init_db(database_url=None):
    """Initialize database connection and create tables"""
    if not database_url:
        database_url = os.getenv('DATABASE_URL')

        # Handle Vercel Postgres URL format
        if database_url and database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)

    if not database_url:
        raise ValueError("DATABASE_URL environment variable is required")

    engine = create_engine(database_url, echo=False)
    Base.metadata.create_all(engine)

    SessionLocal = sessionmaker(bind=engine)
    return engine, SessionLocal


def get_db_session(SessionLocal):
    """Get database session with automatic cleanup"""
    session = SessionLocal()
    try:
        return session
    finally:
        pass  # Session cleanup handled by caller


# Helper functions for common operations
def create_user(session, email, google_id, name=None, profile_picture=None):
    """Create a new user"""
    import uuid

    user = User(
        id=str(uuid.uuid4()),
        email=email,
        google_id=google_id,
        name=name,
        profile_picture=profile_picture,
        last_login=datetime.utcnow()
    )
    session.add(user)
    session.commit()
    return user


def get_user_by_email(session, email):
    """Get user by email"""
    return session.query(User).filter_by(email=email).first()


def get_user_by_google_id(session, google_id):
    """Get user by Google ID"""
    return session.query(User).filter_by(google_id=google_id).first()


def create_api_key(session, user_id, developer_email, app_name=None, app_description=None):
    """Create a new API key for a developer"""
    import uuid

    api_key = DeveloperAPIKey.generate_api_key()

    dev_key = DeveloperAPIKey(
        id=str(uuid.uuid4()),
        user_id=user_id,
        api_key=api_key,
        api_key_prefix=api_key[:8],
        developer_email=developer_email,
        app_name=app_name,
        app_description=app_description,
        is_active=False,  # Requires admin approval
        approved_by_admin=False
    )

    session.add(dev_key)
    session.commit()
    return dev_key


def get_api_key(session, api_key):
    """Get API key by key value"""
    return session.query(DeveloperAPIKey).filter_by(api_key=api_key).first()


def validate_api_key(session, api_key):
    """Validate API key and return associated user"""
    key_obj = get_api_key(session, api_key)

    if not key_obj:
        return None, "Invalid API key"

    if not key_obj.is_active:
        return None, "API key is inactive"

    if not key_obj.approved_by_admin:
        return None, "API key pending admin approval"

    if key_obj.is_expired():
        return None, "API key has expired"

    # Update usage stats
    key_obj.total_requests += 1
    key_obj.last_used_at = datetime.utcnow()
    session.commit()

    return key_obj.user, None
