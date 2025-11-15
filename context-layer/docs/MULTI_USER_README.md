# Context Layer API V2 - Multi-User Edition

## What's New in V2?

Your API has been completely upgraded to support multiple users and third-party developer integrations!

### Key Features

✅ **Multi-User Support** - Multiple users can authenticate and access their own Google Calendar/Gmail data
✅ **OAuth 2.0 Authentication** - Secure Google login for users
✅ **API Key System** - Third-party developers can integrate your API into their apps
✅ **PostgreSQL Database** - Store user credentials, API keys, and cached meeting context
✅ **User-Specific Context** - Each user gets context from their own meetings and emails
✅ **Rate Limiting** - Protect your API with per-key rate limits
✅ **Manual API Key Approval** - You control which developers can access the API
✅ **Context Caching** - Faster responses with 24-hour meeting context cache

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         Your API (V2)                        │
│                    vercel_api_v2.py                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐     ┌──────────────┐                      │
│  │   Frontend   │     │  Third-Party │                      │
│  │    Users     │     │  Developers  │                      │
│  └──────┬───────┘     └──────┬───────┘                      │
│         │                    │                              │
│         │ OAuth 2.0          │ API Keys                     │
│         ▼                    ▼                              │
│  ┌──────────────────────────────────────┐                  │
│  │      Authentication Middleware        │                  │
│  │         (auth.py)                     │                  │
│  └──────────────────────────────────────┘                  │
│         │                    │                              │
│         ▼                    ▼                              │
│  ┌──────────────────────────────────────┐                  │
│  │    User-Specific Context Extraction   │                  │
│  │    (user_context_extractor.py)        │                  │
│  │                                       │                  │
│  │  - Fetch user's Google Calendar       │                  │
│  │  - Search user's Gmail                │                  │
│  │  - Extract from user's Google Docs    │                  │
│  │  - AI-powered context generation      │                  │
│  └──────────────────────────────────────┘                  │
│         │                                                    │
│         ▼                                                    │
│  ┌──────────────────────────────────────┐                  │
│  │       PostgreSQL Database             │                  │
│  │         (models.py)                   │                  │
│  │                                       │                  │
│  │  Tables:                              │                  │
│  │  - users (OAuth tokens)               │                  │
│  │  - developer_api_keys                 │                  │
│  │  - meetings (cached context)          │                  │
│  │  - api_usage_logs                     │                  │
│  └──────────────────────────────────────┘                  │
└─────────────────────────────────────────────────────────────┘
```

---

## Quick Start

### For You (API Owner)

1. **Setup Google OAuth** - See `SETUP_GUIDE.md` Step 1
2. **Deploy to Vercel** - See `SETUP_GUIDE.md` Steps 3-4
3. **Whitelist Users** - Add user emails in Google Cloud Console
4. **Approve API Keys** - Review and approve developer requests

### For End Users

Users who want to use the meeting selector:

1. You must add their email to Google Cloud Console Test Users
2. They authenticate via OAuth:
   ```
   GET https://your-api.vercel.app/api/auth/google
   ```
3. They use their token to access their meetings:
   ```
   GET https://your-api.vercel.app/api/user/meetings
   ```

### For Third-Party Developers

Developers who want to integrate your API:

1. First authenticate as a user (get whitelisted)
2. Request an API key:
   ```
   POST /api/developer/request-key
   ```
3. Wait for your approval
4. Use the API key in their applications:
   ```
   GET /api/meetings
   Authorization: Bearer ctxl_their_api_key
   ```

---

## File Structure

### New Files Created

```
context-layer/
├── models.py                    # Database models (User, APIKey, Meeting)
├── auth.py                      # Authentication middleware and OAuth
├── user_context_extractor.py   # User-specific context extraction
├── vercel_api_v2.py            # New multi-user API
├── API_DOCUMENTATION.md         # Complete API reference
├── SETUP_GUIDE.md              # Deployment and setup instructions
└── MULTI_USER_README.md        # This file
```

### Existing Files (Still Used)

```
context-layer/
├── context_extractor.py        # Original single-user functions
├── meeting_selector.py         # Original meeting selector logic
├── vercel_api.py              # Original demo API (can be deprecated)
├── requirements.txt           # Updated with new dependencies
├── .env.example              # Updated with all required variables
└── vercel.json               # Updated to use vercel_api_v2.py
```

---

## Database Schema

### Users Table
Stores user information and OAuth tokens for accessing Google APIs.

```sql
CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    google_id VARCHAR(255) UNIQUE,
    google_access_token TEXT,
    google_refresh_token TEXT,
    google_token_expiry TIMESTAMP,
    name VARCHAR(255),
    profile_picture VARCHAR(500),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    last_login TIMESTAMP
);
```

### Developer API Keys Table
Stores API keys for third-party developers (requires manual approval).

```sql
CREATE TABLE developer_api_keys (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) REFERENCES users(id),
    api_key VARCHAR(255) UNIQUE NOT NULL,
    api_key_prefix VARCHAR(10),
    developer_email VARCHAR(255) NOT NULL,
    app_name VARCHAR(255),
    app_description TEXT,
    is_active BOOLEAN DEFAULT FALSE,
    approved_by_admin BOOLEAN DEFAULT FALSE,
    total_requests INTEGER DEFAULT 0,
    last_used_at TIMESTAMP,
    rate_limit_per_hour INTEGER DEFAULT 100,
    rate_limit_per_day INTEGER DEFAULT 1000,
    created_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP
);
```

### Meetings Table
Caches meeting context for 24 hours to improve performance.

```sql
CREATE TABLE meetings (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) REFERENCES users(id),
    google_event_id VARCHAR(255),
    title VARCHAR(500),
    date_time TIMESTAMP,
    topics JSON,
    key_terms JSON,
    context_summary TEXT,
    translation_hints JSON,
    email_insights TEXT,
    attendee_count INTEGER DEFAULT 0,
    risk_level VARCHAR(20),
    confidence INTEGER,
    document_count INTEGER DEFAULT 0,
    ai_enhanced BOOLEAN DEFAULT FALSE,
    ai_enhancement TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    cache_expires_at TIMESTAMP
);
```

---

## API Endpoints Summary

### Authentication
- `GET /api/auth/google` - Initiate OAuth
- `GET /api/auth/callback` - OAuth callback
- `GET /api/auth/status` - Check auth status

### User Endpoints (OAuth Token Required)
- `GET /api/user/meetings` - Get user's meetings
- `GET /api/user/meeting-context/<id>` - Get meeting context

### Developer Endpoints (API Key Required)
- `GET /api/meetings` - Get meetings via API key
- `GET /api/meeting-context/<id>` - Get context via API key

### Developer Management (OAuth Token Required)
- `POST /api/developer/request-key` - Request API key
- `GET /api/developer/my-keys` - List your API keys

### Admin Endpoints (Admin Secret Required)
- `POST /api/admin/approve-key/<id>` - Approve API key
- `GET /api/admin/pending-keys` - List pending requests

### Utility
- `GET /api/health` - Health check
- `GET /api/docs` - API documentation

See `API_DOCUMENTATION.md` for complete details and examples.

---

## How User Whitelisting Works

**IMPORTANT:** You control who can use your API by managing the Test Users list in Google Cloud Console.

### Adding a User

1. Go to Google Cloud Console
2. Navigate to "APIs & Services" → "OAuth consent screen"
3. Scroll to "Test users" section
4. Click "Add Users"
5. Enter the user's email address (exactly as they'll use for login)
6. Click "Save"

### What Happens When a User Authenticates

1. User visits `/api/auth/google`
2. They're redirected to Google OAuth consent screen
3. **Google checks if their email is in the Test Users list**
4. If YES: They can authorize and access the API
5. If NO: They see "Access blocked: This app's request is invalid"

### Important Notes

- Users MUST use the exact email address listed in Test Users
- Changes to Test Users may take a few minutes to propagate
- You can add up to 100 test users during testing phase
- To support unlimited users, publish your OAuth app (requires Google verification)

---

## Rate Limiting

Default limits per API key:
- 100 requests/hour
- 1,000 requests/day

You can adjust these in the database:
```sql
UPDATE developer_api_keys
SET rate_limit_per_hour = 500, rate_limit_per_day = 5000
WHERE id = 'key_id';
```

---

## Common Workflows

### Workflow 1: User Accesses Their Own Meetings

```
User → OAuth Login → Token → GET /api/user/meetings → Response
```

### Workflow 2: Developer Integration

```
Developer → OAuth Login → Request API Key →
Admin Approval → API Key →
Developer's App → GET /api/meetings (with API key) → Response
```

### Workflow 3: Meeting Context Extraction

```
Request → Check Cache → If Expired:
  → Fetch Google Calendar
  → Extract Google Docs
  → Search Gmail
  → AI Process Context
  → Store in Cache
→ Return Context
```

---

## Migration from V1 to V2

### What Changed

| V1 (vercel_api.py) | V2 (vercel_api_v2.py) |
|-------------------|---------------------|
| Demo data only | Real user data |
| No authentication | OAuth + API keys |
| Single user | Multi-user |
| No database | PostgreSQL |
| No caching | 24-hour cache |
| Open access | Whitelisted users |

### Migrating

1. **Keep V1 running** - vercel_api.py still works for demo purposes
2. **Deploy V2** - Update vercel.json to use vercel_api_v2.py
3. **Configure OAuth** - Add Google credentials
4. **Set up database** - Create Vercel Postgres
5. **Whitelist users** - Add emails to Google Cloud Console
6. **Test thoroughly** - Verify OAuth flow works
7. **Update clients** - Point frontends to new endpoints

---

## Environment Variables Checklist

Required for production:

- [ ] `GOOGLE_CLIENT_ID`
- [ ] `GOOGLE_CLIENT_SECRET`
- [ ] `OAUTH_REDIRECT_URI`
- [ ] `DATABASE_URL`
- [ ] `DEDALUS_API_KEY`
- [ ] `ADMIN_SECRET`
- [ ] `FLASK_SECRET_KEY`

See `.env.example` for details.

---

## Testing

### Local Testing

```bash
# 1. Set up environment
cp .env.example .env
# Edit .env with your credentials

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run locally
python vercel_api_v2.py

# 4. Test OAuth flow
# Visit: http://localhost:5000/api/auth/google
```

### Production Testing

```bash
# Health check
curl https://your-api.vercel.app/api/health

# Test OAuth (in browser)
https://your-api.vercel.app/api/auth/google

# Test API key endpoint
curl https://your-api.vercel.app/api/meetings \
  -H "Authorization: Bearer ctxl_your_key"
```

---

## Next Steps

1. **Deploy** - Follow `SETUP_GUIDE.md`
2. **Add Users** - Whitelist users in Google Cloud Console
3. **Test** - Verify OAuth flow works
4. **Share with Developers** - Give them `API_DOCUMENTATION.md`
5. **Monitor** - Check Vercel logs and database

---

## Support and Documentation

- **Setup Instructions:** `SETUP_GUIDE.md`
- **API Reference:** `API_DOCUMENTATION.md`
- **This Overview:** `MULTI_USER_README.md`

---

## Security Notes

1. **OAuth tokens are stored encrypted in database** - Ensure DATABASE_URL is secure
2. **API keys start with `ctxl_`** - Easy to identify and rotate
3. **All API keys require manual approval** - You control access
4. **Rate limiting is enforced** - Prevents abuse
5. **Admin endpoints require secret** - Keep ADMIN_SECRET secure

---

## License

Same as your existing project license.
