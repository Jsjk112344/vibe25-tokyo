# Context Layer API V2 - Deployment Checklist

Use this checklist to ensure your multi-user API is properly configured and deployed.

## Pre-Deployment

### ☐ 1. Google Cloud Console Setup

- [ ] Created Google Cloud project
- [ ] Enabled required APIs:
  - [ ] Gmail API
  - [ ] Google Calendar API
  - [ ] Google Docs API
  - [ ] Google+ API (for OAuth)
- [ ] Configured OAuth consent screen
  - [ ] Set app name
  - [ ] Added support email
  - [ ] Added scopes (gmail.readonly, calendar.readonly, docs.readonly, userinfo)
- [ ] Created OAuth 2.0 credentials
  - [ ] Saved Client ID
  - [ ] Saved Client Secret
  - [ ] Added authorized redirect URIs for local and production
- [ ] Added test users (whitelist)
  - [ ] Added your email
  - [ ] Added all user emails who should access the API

### ☐ 2. Database Setup (Vercel Postgres)

- [ ] Created Vercel Postgres database
- [ ] Copied connection string (DATABASE_URL)
- [ ] Selected appropriate region
- [ ] Noted database name

### ☐ 3. Environment Variables Prepared

Create a `.env` file with:

```bash
- [ ] GOOGLE_CLIENT_ID=...
- [ ] GOOGLE_CLIENT_SECRET=...
- [ ] OAUTH_REDIRECT_URI=...
- [ ] DATABASE_URL=...
- [ ] DEDALUS_API_KEY=...
- [ ] ADMIN_SECRET=... (generate new)
- [ ] FLASK_SECRET_KEY=... (generate new)
```

Generate secrets:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
python -c "import secrets; print(secrets.token_hex(32))"
```

### ☐ 4. Local Testing

- [ ] Installed dependencies: `pip install -r requirements.txt`
- [ ] Initialized database: `python init_database.py`
- [ ] Started local server: `python vercel_api_v2.py`
- [ ] Tested health endpoint: `curl http://localhost:5000/api/health`
- [ ] Tested OAuth flow manually
- [ ] Verified database tables created
- [ ] Tested meeting fetch for authenticated user

## Deployment to Vercel

### ☐ 5. Vercel CLI Setup

- [ ] Installed Vercel CLI: `npm install -g vercel`
- [ ] Logged in: `vercel login`
- [ ] Linked project: `vercel link`

### ☐ 6. Set Environment Variables in Vercel

```bash
vercel env add GOOGLE_CLIENT_ID production
vercel env add GOOGLE_CLIENT_SECRET production
vercel env add DEDALUS_API_KEY production
vercel env add DATABASE_URL production
vercel env add ADMIN_SECRET production
vercel env add FLASK_SECRET_KEY production
vercel env add OAUTH_REDIRECT_URI production
```

Or via Vercel Dashboard:
- [ ] Navigate to project settings
- [ ] Go to "Environment Variables"
- [ ] Added all 7 variables
- [ ] Selected "Production" environment

### ☐ 7. Update Configuration Files

- [ ] Updated `vercel.json` to use `vercel_api_v2.py`
- [ ] Verified `requirements.txt` has all dependencies
- [ ] Confirmed `.gitignore` excludes:
  - [ ] `.env`
  - [ ] `token.json`
  - [ ] `credentials.json`
  - [ ] `__pycache__/`

### ☐ 8. Deploy

```bash
- [ ] Run: `vercel --prod`
- [ ] Noted deployment URL
- [ ] Verified deployment succeeded
```

## Post-Deployment

### ☐ 9. Update OAuth Redirect URIs

- [ ] Go to Google Cloud Console
- [ ] APIs & Services → Credentials
- [ ] Edit OAuth 2.0 Client ID
- [ ] Added production redirect URI: `https://YOUR-DOMAIN.vercel.app/api/auth/callback`
- [ ] Saved changes

### ☐ 10. Initialize Production Database

```bash
# Connect to production database
vercel postgres connect

# Verify tables exist
\dt

# If tables don't exist, run init script with prod DATABASE_URL
python init_database.py
```

### ☐ 11. Test Production Deployment

#### Health Check
```bash
curl https://YOUR-DOMAIN.vercel.app/api/health
```
Expected: `{"status": "healthy", ...}`

#### OAuth Flow
- [ ] Visit: `https://YOUR-DOMAIN.vercel.app/api/auth/google`
- [ ] Completed Google authentication
- [ ] Received user token in callback
- [ ] Checked database for new user record

#### API Endpoints
```bash
# Get meetings (requires user token)
curl https://YOUR-DOMAIN.vercel.app/api/user/meetings \
  -H "Authorization: Bearer USER_TOKEN"
```

### ☐ 12. Request and Approve First API Key

#### As User:
```bash
curl -X POST https://YOUR-DOMAIN.vercel.app/api/developer/request-key \
  -H "Authorization: Bearer USER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "developer_email": "test@example.com",
    "app_name": "Test App",
    "app_description": "Testing API key flow"
  }'
```
- [ ] Saved API key from response

#### As Admin:
```bash
# Get pending keys
curl https://YOUR-DOMAIN.vercel.app/api/admin/pending-keys \
  -H "X-Admin-Secret: YOUR_ADMIN_SECRET"

# Approve key
curl -X POST https://YOUR-DOMAIN.vercel.app/api/admin/approve-key/KEY_ID \
  -H "X-Admin-Secret: YOUR_ADMIN_SECRET"
```

#### Test API Key:
```bash
curl https://YOUR-DOMAIN.vercel.app/api/meetings \
  -H "Authorization: Bearer ctxl_API_KEY"
```

## User Onboarding

### ☐ 13. Add Users to Whitelist

For each user who needs access:

- [ ] Add email to Google Cloud Console Test Users
- [ ] Send them the OAuth URL: `https://YOUR-DOMAIN.vercel.app/api/auth/google`
- [ ] Verify they can authenticate successfully
- [ ] Confirm user appears in database

### ☐ 14. Developer Documentation

- [ ] Share `API_DOCUMENTATION.md` with developers
- [ ] Provide examples from `examples/` directory
- [ ] Explain API key request process
- [ ] Set expectations for approval time

## Monitoring & Maintenance

### ☐ 15. Set Up Monitoring

- [ ] Configured Vercel notifications
- [ ] Set up error tracking (Sentry, etc.)
- [ ] Scheduled weekly review of:
  - [ ] Pending API key requests
  - [ ] Error logs
  - [ ] Database size
  - [ ] API usage patterns

### ☐ 16. Documentation

- [ ] Created internal runbook for common tasks
- [ ] Documented admin workflows
- [ ] Created FAQ for developers
- [ ] Set up support channel (email/Slack/Discord)

### ☐ 17. Security Review

- [ ] All secrets stored in environment variables
- [ ] No credentials committed to git
- [ ] HTTPS enforced for all endpoints
- [ ] Rate limiting configured
- [ ] API keys require manual approval
- [ ] Database connection string is secure
- [ ] Admin endpoints require admin secret

## Regular Maintenance Tasks

### Weekly
- [ ] Review pending API key requests
- [ ] Check error logs in Vercel dashboard
- [ ] Review API usage stats: `python admin_cli.py stats`

### Monthly
- [ ] Clean up old data: `python admin_cli.py cleanup --days 30`
- [ ] Review and adjust rate limits if needed
- [ ] Check database size and optimize if needed
- [ ] Review inactive users

### Quarterly
- [ ] Rotate ADMIN_SECRET
- [ ] Rotate FLASK_SECRET_KEY
- [ ] Review and revoke unused API keys
- [ ] Update dependencies: `pip list --outdated`

## Troubleshooting

### Common Issues

#### "Invalid OAuth state"
- [ ] Check FLASK_SECRET_KEY is set
- [ ] Clear browser cookies
- [ ] Verify redirect URI matches exactly

#### "User not whitelisted"
- [ ] Confirm email in Google Cloud Console Test Users
- [ ] Wait 5 minutes for changes to propagate
- [ ] Check email spelling matches exactly

#### "Database connection failed"
- [ ] Verify DATABASE_URL environment variable
- [ ] Check database is running
- [ ] Confirm connection string format: `postgresql://...`

#### "API key not working"
- [ ] Verify key is approved: Check `approved_by_admin = true`
- [ ] Confirm key is active: Check `is_active = true`
- [ ] Check Authorization header format: `Bearer ctxl_xxx`

## Rollback Plan

If something goes wrong:

1. **Quick rollback to V1:**
   ```bash
   # Edit vercel.json
   # Change: "src": "vercel_api_v2.py"
   # To: "src": "vercel_api.py"

   vercel --prod
   ```

2. **Disable new user signups:**
   - Remove all Test Users from Google Cloud Console

3. **Revoke all API keys:**
   ```sql
   UPDATE developer_api_keys SET is_active = FALSE;
   ```

## Success Criteria

Deployment is successful when:

- [ ] Health endpoint returns 200
- [ ] OAuth flow works end-to-end
- [ ] Users can authenticate and access their meetings
- [ ] API keys can be requested and approved
- [ ] Approved API keys work for /api/meetings endpoint
- [ ] Database is populated with user data
- [ ] No errors in Vercel logs
- [ ] Rate limiting is enforced
- [ ] All environment variables are set
- [ ] Documentation is accessible to users

## Support Contacts

- **Vercel Support:** https://vercel.com/support
- **Google Cloud Support:** https://console.cloud.google.com/support
- **Your Email:** your-email@example.com

---

## Quick Command Reference

```bash
# Deploy to production
vercel --prod

# View logs
vercel logs --follow

# Connect to database
vercel postgres connect

# Admin CLI commands
python admin_cli.py stats
python admin_cli.py keys list --pending
python admin_cli.py keys approve KEY_ID
python admin_cli.py users list
python admin_cli.py cleanup --days 30
```

---

**Last Updated:** 2025-01-15
**Version:** 2.0.0
