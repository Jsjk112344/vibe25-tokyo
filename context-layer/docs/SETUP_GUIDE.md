# Context Layer API V2 - Setup and Deployment Guide

## Overview

This guide will walk you through setting up the multi-user Context Layer API from scratch, including database setup, OAuth configuration, and deployment to Vercel.

---

## Prerequisites

- Python 3.8+
- Google Cloud Console account
- Vercel account
- PostgreSQL database (Vercel Postgres recommended)

---

## Step 1: Google Cloud Console Setup

### 1.1 Create a New Project

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Click "Select a Project" → "New Project"
3. Name it "Context Layer API" (or your preferred name)
4. Click "Create"

### 1.2 Enable Required APIs

1. In the sidebar, go to "APIs & Services" → "Library"
2. Search for and enable these APIs:
   - Gmail API
   - Google Calendar API
   - Google Docs API
   - Google+ API (for OAuth user info)

### 1.3 Configure OAuth Consent Screen

1. Go to "APIs & Services" → "OAuth consent screen"
2. Select "External" user type → Click "Create"
3. Fill in the required fields:
   - **App name:** Context Layer API
   - **User support email:** Your email
   - **Developer contact:** Your email
4. Click "Save and Continue"
5. On "Scopes" page:
   - Click "Add or Remove Scopes"
   - Add these scopes:
     - `.../auth/gmail.readonly`
     - `.../auth/calendar.readonly`
     - `.../auth/documents.readonly`
     - `.../auth/userinfo.email`
     - `.../auth/userinfo.profile`
     - `openid`
   - Click "Update" → "Save and Continue"
6. On "Test users" page:
   - Click "Add Users"
   - **Add the email addresses of all users who will use your app**
   - This is where you whitelist users who can access the API
   - Click "Save and Continue"

### 1.4 Create OAuth Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. Select "Web application"
4. Configure:
   - **Name:** Context Layer Web Client
   - **Authorized JavaScript origins:**
     - `http://localhost:5000` (for local testing)
     - `https://your-domain.vercel.app` (your production domain)
   - **Authorized redirect URIs:**
     - `http://localhost:5000/api/auth/callback` (for local)
     - `https://your-domain.vercel.app/api/auth/callback` (for production)
5. Click "Create"
6. **Save your Client ID and Client Secret** - you'll need these

---

## Step 2: Local Development Setup

### 2.1 Clone and Install Dependencies

```bash
cd context-layer
pip install -r requirements.txt
```

### 2.2 Configure Environment Variables

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and fill in your credentials:

```bash
# Dedalus AI API Key
DEDALUS_API_KEY=your_dedalus_api_key_here

# Google OAuth (from Step 1.4)
GOOGLE_CLIENT_ID=your_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your_client_secret

# OAuth Redirect URI (for local development)
OAUTH_REDIRECT_URI=http://localhost:5000/api/auth/callback

# PostgreSQL Database (see Step 3 for setup)
DATABASE_URL=postgresql://user:password@localhost:5432/context_layer

# Admin Secret (generate a random string)
ADMIN_SECRET=$(python -c "import secrets; print(secrets.token_urlsafe(32))")

# Flask Secret Key (generate a random string)
FLASK_SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
```

### 2.3 Set Up Local PostgreSQL (Optional for Local Testing)

If you want to test locally with a database:

```bash
# Install PostgreSQL
# On Ubuntu/Debian:
sudo apt-get install postgresql postgresql-contrib

# On macOS:
brew install postgresql

# Create database
createdb context_layer

# Update DATABASE_URL in .env
DATABASE_URL=postgresql://localhost:5432/context_layer
```

### 2.4 Run Locally

```bash
python vercel_api_v2.py
```

The API will start at `http://localhost:5000`

Test it:
```bash
curl http://localhost:5000/api/health
```

---

## Step 3: Vercel Postgres Setup

### 3.1 Create Vercel Postgres Database

1. Go to [Vercel Dashboard](https://vercel.com/dashboard)
2. Select your project (or create a new one)
3. Go to "Storage" tab
4. Click "Create Database"
5. Select "Postgres"
6. Choose a name: `context-layer-db`
7. Select region (choose closest to your users)
8. Click "Create"

### 3.2 Get Database Credentials

1. After creation, click on your database
2. Go to "Settings" tab
3. Copy the connection string from "Postgres URL"
4. It should look like:
   ```
   postgres://default:xxx@xxx-pooler.postgres.vercel.com:5432/verceldb
   ```

---

## Step 4: Vercel Deployment

### 4.1 Install Vercel CLI

```bash
npm install -g vercel
```

### 4.2 Login to Vercel

```bash
vercel login
```

### 4.3 Set Environment Variables in Vercel

```bash
# Set all environment variables
vercel env add GOOGLE_CLIENT_ID
# Paste your Google Client ID when prompted

vercel env add GOOGLE_CLIENT_SECRET
# Paste your Google Client Secret

vercel env add DEDALUS_API_KEY
# Paste your Dedalus API key

vercel env add DATABASE_URL
# Paste your Vercel Postgres connection string

vercel env add ADMIN_SECRET
# Paste a secure random string

vercel env add FLASK_SECRET_KEY
# Paste a secure random string

vercel env add OAUTH_REDIRECT_URI
# Enter: https://your-domain.vercel.app/api/auth/callback
```

Or use the Vercel Dashboard:
1. Go to your project settings
2. Go to "Environment Variables"
3. Add all variables listed above

### 4.4 Deploy

```bash
vercel --prod
```

Your API will be live at `https://your-project.vercel.app`

### 4.5 Update Google OAuth Redirect URI

1. Go back to Google Cloud Console
2. "APIs & Services" → "Credentials"
3. Edit your OAuth client
4. Update "Authorized redirect URIs" to include:
   ```
   https://your-actual-vercel-domain.vercel.app/api/auth/callback
   ```
5. Save

---

## Step 5: Adding Users

### 5.1 Whitelist Users in Google Cloud Console

**IMPORTANT:** Only whitelisted users can use your API.

1. Go to Google Cloud Console
2. "APIs & Services" → "OAuth consent screen"
3. Scroll to "Test users"
4. Click "Add Users"
5. **Enter the email addresses** of users you want to allow
6. Click "Save"

Users must:
- Be added to the Test Users list in Google Cloud Console
- Use the email address exactly as listed
- Authenticate via the OAuth flow

### 5.2 How Users Authenticate

Users authenticate by:

**Option 1: Via Your Frontend**
```javascript
// Your frontend calls
const response = await fetch('https://your-api.vercel.app/api/auth/google');
const { authorization_url } = await response.json();

// Redirect user to Google
window.location.href = authorization_url;

// After callback, you get a user token
// Store this token and use it for API calls
```

**Option 2: Direct API Access**
Users can visit:
```
https://your-api.vercel.app/api/auth/google
```

They'll be redirected to Google, authorize, and receive their token.

---

## Step 6: API Key Management for Developers

### 6.1 How Third-Party Developers Get API Keys

1. Developer authenticates as a user first (Step 5)
2. Developer requests an API key:
```bash
curl -X POST https://your-api.vercel.app/api/developer/request-key \
  -H "Authorization: Bearer user_token" \
  -H "Content-Type: application/json" \
  -d '{
    "developer_email": "dev@example.com",
    "app_name": "My Translation App",
    "app_description": "Integration with translation service"
  }'
```

3. API key is created but **inactive** (requires your approval)

### 6.2 Approving API Keys (Admin)

View pending requests:
```bash
curl https://your-api.vercel.app/api/admin/pending-keys \
  -H "X-Admin-Secret: your_admin_secret"
```

Approve a key:
```bash
curl -X POST https://your-api.vercel.app/api/admin/approve-key/KEY_ID \
  -H "X-Admin-Secret: your_admin_secret"
```

### 6.3 Developers Use Approved API Keys

Once approved, developers use the API key:
```bash
curl https://your-api.vercel.app/api/meetings \
  -H "Authorization: Bearer ctxl_their_api_key"
```

---

## Step 7: Testing the Complete Flow

### 7.1 Test User Authentication

```bash
# Get OAuth URL
curl https://your-api.vercel.app/api/auth/google

# Visit the URL in browser, authorize
# You'll be redirected to callback with token

# Test authenticated endpoint
curl https://your-api.vercel.app/api/user/meetings \
  -H "Authorization: Bearer YOUR_USER_TOKEN"
```

### 7.2 Test API Key Flow

```bash
# Request API key (as authenticated user)
curl -X POST https://your-api.vercel.app/api/developer/request-key \
  -H "Authorization: Bearer YOUR_USER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "developer_email": "test@example.com",
    "app_name": "Test App"
  }'

# Save the API key returned

# Approve it (as admin)
curl -X POST https://your-api.vercel.app/api/admin/approve-key/KEY_ID \
  -H "X-Admin-Secret: your_admin_secret"

# Use API key
curl https://your-api.vercel.app/api/meetings \
  -H "Authorization: Bearer ctxl_your_api_key"
```

---

## Step 8: Monitoring and Maintenance

### 8.1 View Logs

```bash
# Vercel logs
vercel logs

# Or in Vercel Dashboard → Your Project → Logs
```

### 8.2 Database Management

Access your database:
```bash
# Using Vercel CLI
vercel postgres connect

# Or use any PostgreSQL client with your connection string
psql "postgres://default:xxx@xxx-pooler.postgres.vercel.com:5432/verceldb"
```

View users:
```sql
SELECT * FROM users;
```

View API keys:
```sql
SELECT * FROM developer_api_keys;
```

---

## Troubleshooting

### Issue: "Invalid OAuth state"
- Clear browser cookies/session
- Make sure FLASK_SECRET_KEY is set consistently

### Issue: "User not whitelisted"
- Add user email to Test Users in Google Cloud Console
- Wait a few minutes for changes to propagate

### Issue: "Database connection failed"
- Verify DATABASE_URL is correct
- Check if Vercel Postgres is in same region
- Ensure connection string starts with `postgresql://` not `postgres://`

### Issue: "API key not working"
- Check if API key is approved (`approved_by_admin = true`)
- Check if API key is active (`is_active = true`)
- Verify Authorization header format: `Bearer ctxl_xxx`

---

## Security Best Practices

1. **Never commit credentials** - Always use environment variables
2. **Rotate secrets regularly** - Update ADMIN_SECRET and FLASK_SECRET_KEY periodically
3. **Monitor API usage** - Check logs for suspicious activity
4. **Rate limit aggressively** - Default is 100/hour, 1000/day per API key
5. **Approve API keys manually** - Review each developer request carefully
6. **Use HTTPS only** - Never allow HTTP in production

---

## Next Steps

1. Build a frontend for easier user management
2. Implement JWT tokens instead of simple session tokens
3. Add API key revocation endpoint
4. Create usage analytics dashboard
5. Set up monitoring and alerts

---

## Support

For issues or questions, see `API_DOCUMENTATION.md` or contact support.
