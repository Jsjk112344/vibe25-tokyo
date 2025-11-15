# Context Layer API V2 - Developer Documentation

## Overview

The Context Layer API provides AI-powered meeting context extraction for improving translation accuracy. This API allows developers to integrate meeting context analysis into their applications.

**Version:** 2.0.0
**Base URL:** `https://your-domain.vercel.app` (or `http://localhost:5000` for local development)

---

## Authentication

The API supports two authentication methods:

### 1. User Authentication (OAuth 2.0)

For frontend applications where users access their own Google Calendar and Gmail data.

**Flow:**
1. Call `GET /api/auth/google` to get authorization URL
2. Redirect user to Google OAuth consent screen
3. User authorizes and is redirected to callback URL
4. Receive user token from callback
5. Use token in `Authorization: Bearer <token>` header for subsequent requests

### 2. API Key Authentication

For third-party developers integrating the API into their applications.

**Flow:**
1. Authenticate as a user first (using OAuth)
2. Request an API key via `POST /api/developer/request-key`
3. Wait for admin approval
4. Use API key in `Authorization: Bearer <api_key>` header

**API Key Format:** `ctxl_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

---

## Endpoints

### Authentication Endpoints

#### `GET /api/auth/google`

Initiate Google OAuth flow.

**Response:**
```json
{
  "success": true,
  "authorization_url": "https://accounts.google.com/o/oauth2/auth?..."
}
```

#### `GET /api/auth/callback`

OAuth callback endpoint (handled automatically by redirect).

**Query Parameters:**
- `code`: Authorization code from Google
- `state`: OAuth state for verification

**Response:**
```json
{
  "success": true,
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "name": "John Doe",
    "profile_picture": "https://...",
    "is_active": true,
    "created_at": "2025-01-15T10:00:00Z",
    "last_login": "2025-01-15T10:00:00Z"
  },
  "token": "user@example.com",
  "message": "Successfully authenticated with Google"
}
```

#### `GET /api/auth/status`

Check current authentication status.

**Headers:**
```
Authorization: Bearer <user_token>
```

**Response:**
```json
{
  "success": true,
  "authenticated": true,
  "user": { ... }
}
```

---

### User Endpoints (Require User Auth)

#### `GET /api/user/meetings`

Get authenticated user's upcoming meetings.

**Headers:**
```
Authorization: Bearer <user_token>
```

**Query Parameters:**
- `limit` (optional): Number of meetings to return (default: 10)

**Response:**
```json
{
  "success": true,
  "meetings": [
    {
      "id": "1vnt678duhfmj9rnrqlrv8fmfa",
      "title": "Q4 SMS feature launch",
      "date_time": "2025-11-13T14:00:00Z",
      "attendee_count": 3,
      "has_documents": true,
      "preview": "Discussing the implementation and launch of SMS..."
    }
  ],
  "total_count": 1
}
```

#### `GET /api/user/meeting-context/<meeting_id>`

Get detailed context for a specific meeting.

**Headers:**
```
Authorization: Bearer <user_token>
```

**Response:**
```json
{
  "success": true,
  "context": {
    "meeting_id": "1vnt678duhfmj9rnrqlrv8fmfa",
    "title": "Q4 SMS feature launch",
    "date_time": "2025-11-13T14:00:00Z",
    "topics": [
      "Implementation Plan Discussion",
      "Technical Architecture Review",
      "Character Limits and Concatenation Strategy"
    ],
    "key_terms": [
      "SMS (Short Message Service)",
      "Push Notification",
      "Character Limits",
      "Concatenation",
      "Beta Testing Rollout"
    ],
    "context_summary": "Discussing the implementation and launch of SMS text message notifications...",
    "translation_hints": {
      "industry": "software and telecommunications",
      "formality": "moderately formal",
      "cultural_context": "need to accommodate multiple languages",
      "ambiguous_terms": {
        "concatenation": "linking multiple SMS for longer texts",
        "text": "refers to SMS/text messages, not generic text content"
      }
    },
    "email_insights": "Found 2 related emails discussing SMS implementation",
    "attendee_count": 3,
    "risk_level": "medium",
    "confidence": 87,
    "document_count": 1
  },
  "cached": false
}
```

---

### Developer API Endpoints (Require API Key)

#### `GET /api/meetings`

Get meetings for the API key owner.

**Headers:**
```
Authorization: Bearer ctxl_your_api_key_here
```

**Query Parameters:**
- `limit` (optional): Number of meetings to return (default: 10)

**Response:**
```json
{
  "success": true,
  "meetings": [
    {
      "id": "meeting_id",
      "title": "Meeting Title",
      "date_time": "2025-11-13T14:00:00Z",
      "attendee_count": 3,
      "risk_level": "medium",
      "preview": "Meeting description..."
    }
  ],
  "total_count": 1
}
```

#### `GET /api/meeting-context/<meeting_id>`

Get meeting context via API key.

**Headers:**
```
Authorization: Bearer ctxl_your_api_key_here
```

**Query Parameters:**
- `enhance` (optional): Enable AI enhancement (values: `true` or `false`, default: `false`)

**Response:**
```json
{
  "success": true,
  "context": { ... },
  "enhanced": false
}
```

---

### Developer Management Endpoints

#### `POST /api/developer/request-key`

Request a new API key (requires user authentication).

**Headers:**
```
Authorization: Bearer <user_token>
```

**Request Body:**
```json
{
  "developer_email": "developer@example.com",
  "app_name": "My Translation App",
  "app_description": "Integration with translation service"
}
```

**Response:**
```json
{
  "success": true,
  "message": "API key created. Pending admin approval.",
  "api_key": {
    "id": "uuid",
    "api_key": "ctxl_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    "api_key_prefix": "ctxl_xxx",
    "developer_email": "developer@example.com",
    "app_name": "My Translation App",
    "is_active": false,
    "approved_by_admin": false,
    "created_at": "2025-01-15T10:00:00Z"
  },
  "note": "Save this API key securely. It will not be shown again."
}
```

#### `GET /api/developer/my-keys`

Get all API keys for the authenticated user.

**Headers:**
```
Authorization: Bearer <user_token>
```

**Response:**
```json
{
  "success": true,
  "api_keys": [
    {
      "id": "uuid",
      "api_key_prefix": "ctxl_xxx",
      "developer_email": "developer@example.com",
      "app_name": "My Translation App",
      "is_active": true,
      "approved_by_admin": true,
      "total_requests": 1523,
      "last_used_at": "2025-01-15T09:30:00Z",
      "created_at": "2025-01-10T10:00:00Z"
    }
  ]
}
```

---

### Admin Endpoints

#### `POST /api/admin/approve-key/<key_id>`

Approve a pending API key (admin only).

**Headers:**
```
X-Admin-Secret: your_admin_secret
```

**Response:**
```json
{
  "success": true,
  "message": "API key approved",
  "api_key": { ... }
}
```

#### `GET /api/admin/pending-keys`

Get all pending API key requests (admin only).

**Headers:**
```
X-Admin-Secret: your_admin_secret
```

**Response:**
```json
{
  "success": true,
  "pending_keys": [
    {
      "id": "uuid",
      "developer_email": "dev@example.com",
      "app_name": "App Name",
      "is_active": false,
      "approved_by_admin": false,
      "created_at": "2025-01-15T10:00:00Z"
    }
  ]
}
```

---

### Utility Endpoints

#### `GET /api/health`

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "context-layer-api-v2",
  "version": "2.0.0",
  "features": [
    "multi_user_support",
    "oauth_authentication",
    "api_key_support",
    "meeting_context_analysis",
    "smart_email_search",
    "context_caching"
  ],
  "database": "connected"
}
```

#### `GET /api/docs`

Get full API documentation in JSON format.

**Response:**
```json
{
  "version": "2.0.0",
  "authentication": { ... },
  "endpoints": { ... },
  "examples": { ... }
}
```

---

## Rate Limits

Default rate limits per API key:
- **100 requests per hour**
- **1,000 requests per day**

Rate limits can be adjusted on a per-key basis by admins.

---

## Error Responses

All error responses follow this format:

```json
{
  "success": false,
  "error": "Error message here"
}
```

### Common HTTP Status Codes

- `200 OK` - Request successful
- `400 Bad Request` - Invalid request parameters
- `401 Unauthorized` - Missing or invalid authentication
- `404 Not Found` - Resource not found
- `429 Too Many Requests` - Rate limit exceeded
- `500 Internal Server Error` - Server error

---

## Integration Examples

### JavaScript/Node.js

```javascript
// Step 1: Authenticate user via OAuth
const authResponse = await fetch('https://your-api.vercel.app/api/auth/google');
const { authorization_url } = await authResponse.json();

// Redirect user to authorization_url
window.location.href = authorization_url;

// Step 2: After callback, use token to get meetings
const token = 'user_token_from_callback';

const meetingsResponse = await fetch('https://your-api.vercel.app/api/user/meetings?limit=5', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

const { meetings } = await meetingsResponse.json();

// Step 3: Get context for a specific meeting
const meetingId = meetings[0].id;

const contextResponse = await fetch(`https://your-api.vercel.app/api/user/meeting-context/${meetingId}`, {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

const { context } = await contextResponse.json();

// Use context in your translation system
console.log('Translation hints:', context.translation_hints);
console.log('Ambiguous terms:', context.translation_hints.ambiguous_terms);
```

### Python

```python
import requests

# Using API key for server-to-server integration
API_KEY = "ctxl_your_api_key_here"
BASE_URL = "https://your-api.vercel.app"

headers = {
    "Authorization": f"Bearer {API_KEY}"
}

# Get meetings
response = requests.get(f"{BASE_URL}/api/meetings?limit=10", headers=headers)
meetings = response.json()['meetings']

# Get context for first meeting
meeting_id = meetings[0]['id']
context_response = requests.get(
    f"{BASE_URL}/api/meeting-context/{meeting_id}",
    headers=headers
)

context = context_response.json()['context']

# Use context to improve translations
translation_hints = context['translation_hints']
ambiguous_terms = translation_hints['ambiguous_terms']

print(f"Industry: {translation_hints['industry']}")
print(f"Formality: {translation_hints['formality']}")
print(f"Ambiguous terms: {ambiguous_terms}")
```

### cURL

```bash
# Request an API key
curl -X POST https://your-api.vercel.app/api/developer/request-key \
  -H "Authorization: Bearer user_token" \
  -H "Content-Type: application/json" \
  -d '{
    "developer_email": "dev@example.com",
    "app_name": "My Translation App",
    "app_description": "Integration with translation service"
  }'

# Get meetings using API key
curl https://your-api.vercel.app/api/meetings?limit=5 \
  -H "Authorization: Bearer ctxl_your_api_key_here"

# Get meeting context
curl https://your-api.vercel.app/api/meeting-context/meeting_id_here \
  -H "Authorization: Bearer ctxl_your_api_key_here"
```

---

## Database Setup

The API requires PostgreSQL. For Vercel deployment:

1. Create a Vercel Postgres database
2. Add `DATABASE_URL` environment variable
3. Database tables are created automatically on first run

### Required Environment Variables

```bash
# Google OAuth
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
OAUTH_REDIRECT_URI=https://your-domain.vercel.app/api/auth/callback

# Database
DATABASE_URL=postgresql://user:password@host:port/dbname

# Dedalus AI
DEDALUS_API_KEY=your_dedalus_api_key

# Admin
ADMIN_SECRET=your_admin_secret_for_approving_keys

# Flask
FLASK_SECRET_KEY=your_flask_secret_key
```

---

## Support

For issues or questions:
- GitHub: [Your Repository]
- Email: support@yourdomain.com

---

## Changelog

### Version 2.0.0 (2025-11-15)
- Multi-user support with PostgreSQL
- OAuth 2.0 authentication
- API key system for third-party developers
- User-specific context extraction
- Context caching for improved performance
- Rate limiting
- Admin approval workflow for API keys
