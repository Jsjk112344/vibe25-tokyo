# Admin Quick Reference - Context Layer API V2

Quick commands and workflows for managing your multi-user API.

---

## Adding New Users

### Step 1: Whitelist in Google Cloud Console
1. Go to https://console.cloud.google.com
2. Select your project
3. APIs & Services → OAuth consent screen
4. Scroll to "Test users"
5. Click "Add Users"
6. Enter user email (e.g., `newuser@gmail.com`)
7. Click "Save"

### Step 2: Share OAuth URL
Send user this link:
```
https://your-api.vercel.app/api/auth/google
```

They'll authenticate and can start using the API!

---

## Managing API Keys

### View Pending API Key Requests

```bash
curl https://your-api.vercel.app/api/admin/pending-keys \
  -H "X-Admin-Secret: YOUR_ADMIN_SECRET"
```

Response shows:
- Developer email
- App name
- App description
- Request date

### Approve an API Key

```bash
curl -X POST https://your-api.vercel.app/api/admin/approve-key/KEY_ID \
  -H "X-Admin-Secret: YOUR_ADMIN_SECRET"
```

Replace `KEY_ID` with the ID from pending keys list.

### Database Commands (via Vercel CLI)

```bash
# Connect to database
vercel postgres connect

# View all users
SELECT email, name, created_at, last_login FROM users;

# View all API keys
SELECT api_key_prefix, developer_email, app_name, is_active, approved_by_admin, total_requests
FROM developer_api_keys;

# View pending API key requests
SELECT id, developer_email, app_name, app_description, created_at
FROM developer_api_keys
WHERE approved_by_admin = FALSE;

# Approve API key in database
UPDATE developer_api_keys
SET is_active = TRUE, approved_by_admin = TRUE
WHERE id = 'key_id_here';

# Revoke API key
UPDATE developer_api_keys
SET is_active = FALSE
WHERE id = 'key_id_here';

# View API usage stats
SELECT dk.app_name, COUNT(*) as request_count, MAX(al.timestamp) as last_request
FROM api_usage_logs al
JOIN developer_api_keys dk ON al.api_key_id = dk.id
GROUP BY dk.app_name;

# View most active API keys
SELECT api_key_prefix, developer_email, total_requests, last_used_at
FROM developer_api_keys
ORDER BY total_requests DESC
LIMIT 10;
```

---

## Monitoring

### Check API Health

```bash
curl https://your-api.vercel.app/api/health
```

### View Vercel Logs

```bash
# Recent logs
vercel logs

# Follow logs in real-time
vercel logs --follow

# Logs for specific function
vercel logs --function=vercel_api_v2
```

### Monitor Database Size

```bash
vercel postgres connect

# Check table sizes
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

# Count records
SELECT 'users' as table_name, COUNT(*) FROM users
UNION ALL
SELECT 'api_keys', COUNT(*) FROM developer_api_keys
UNION ALL
SELECT 'meetings', COUNT(*) FROM meetings
UNION ALL
SELECT 'usage_logs', COUNT(*) FROM api_usage_logs;
```

---

## Common Tasks

### Reset User's OAuth Token

If a user's token is expired or invalid:

```sql
-- Connect to database
vercel postgres connect

-- Remove user's tokens (they'll need to re-authenticate)
UPDATE users
SET google_access_token = NULL,
    google_refresh_token = NULL,
    google_token_expiry = NULL
WHERE email = 'user@example.com';
```

User must re-authenticate at: `https://your-api.vercel.app/api/auth/google`

### Change API Key Rate Limits

```sql
-- Increase limits for specific developer
UPDATE developer_api_keys
SET rate_limit_per_hour = 500,
    rate_limit_per_day = 10000
WHERE developer_email = 'trusted@developer.com';

-- View current rate limits
SELECT developer_email, app_name, rate_limit_per_hour, rate_limit_per_day
FROM developer_api_keys
WHERE is_active = TRUE;
```

### Clear Old Cached Meetings

```sql
-- Delete meeting cache older than 7 days
DELETE FROM meetings
WHERE created_at < NOW() - INTERVAL '7 days';

-- Clear all cache (force fresh data)
DELETE FROM meetings;
```

### Delete User Account

```sql
-- Delete user and all associated data (cascades to API keys and meetings)
DELETE FROM users WHERE email = 'user@example.com';
```

### Rotate Admin Secret

1. Generate new secret:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

2. Update in Vercel:
```bash
vercel env add ADMIN_SECRET production
# Paste new secret
```

3. Redeploy:
```bash
vercel --prod
```

---

## Troubleshooting

### User Can't Authenticate

**Check:**
1. Is user's email in Google Cloud Console Test Users?
2. Are they using the exact email address listed?
3. Is OAuth consent screen properly configured?

**Fix:**
```bash
# Verify in Google Cloud Console
# APIs & Services → OAuth consent screen → Test users

# If user exists, try clearing their session
# Have them clear browser cookies and retry
```

### API Key Not Working

**Check:**
```sql
SELECT id, api_key_prefix, is_active, approved_by_admin
FROM developer_api_keys
WHERE api_key = 'ctxl_the_full_key';
```

**Fix:**
```sql
-- If not approved
UPDATE developer_api_keys
SET is_active = TRUE, approved_by_admin = TRUE
WHERE id = 'key_id';

-- If expired
UPDATE developer_api_keys
SET expires_at = NULL
WHERE id = 'key_id';
```

### Rate Limit Issues

**Check recent requests:**
```sql
SELECT COUNT(*), MAX(timestamp)
FROM api_usage_logs
WHERE api_key_id = 'key_id'
  AND timestamp > NOW() - INTERVAL '1 hour';
```

**Temporarily increase limits:**
```sql
UPDATE developer_api_keys
SET rate_limit_per_hour = 1000
WHERE id = 'key_id';
```

### Database Connection Failed

**Check environment variable:**
```bash
vercel env ls

# Ensure DATABASE_URL is set for production
# Format should be: postgresql://...
```

**Test connection:**
```bash
vercel postgres connect
# If this fails, database is misconfigured
```

---

## Emergency Procedures

### Disable All API Keys

```sql
UPDATE developer_api_keys SET is_active = FALSE;
```

### Disable Specific User

```sql
UPDATE users SET is_active = FALSE WHERE email = 'user@example.com';
```

### Clear All Usage Logs (Free Up Space)

```sql
-- Keep last 7 days only
DELETE FROM api_usage_logs
WHERE timestamp < NOW() - INTERVAL '7 days';
```

### Emergency Rollback to V1 API

1. Edit `vercel.json`:
```json
{
  "src": "vercel_api.py",  // Change back from vercel_api_v2.py
  "use": "@vercel/python"
}
```

2. Deploy:
```bash
vercel --prod
```

---

## Regular Maintenance Schedule

### Weekly
- Review pending API key requests
- Check for unusual usage patterns
- Review error logs

### Monthly
- Clear old usage logs (keep last 30 days)
- Review and adjust rate limits
- Check database size

### Quarterly
- Rotate ADMIN_SECRET
- Rotate FLASK_SECRET_KEY
- Review and remove inactive users
- Audit API key usage

---

## Useful SQL Queries

### Most Active Users
```sql
SELECT u.email, u.name, COUNT(m.id) as meeting_count
FROM users u
LEFT JOIN meetings m ON u.id = m.user_id
GROUP BY u.id
ORDER BY meeting_count DESC;
```

### API Keys by Activity
```sql
SELECT
    developer_email,
    app_name,
    total_requests,
    last_used_at,
    CASE
        WHEN last_used_at > NOW() - INTERVAL '7 days' THEN 'Active'
        WHEN last_used_at > NOW() - INTERVAL '30 days' THEN 'Moderate'
        ELSE 'Inactive'
    END as activity_level
FROM developer_api_keys
WHERE approved_by_admin = TRUE
ORDER BY last_used_at DESC;
```

### Cache Hit Rate
```sql
SELECT
    COUNT(*) as total_meetings,
    SUM(CASE WHEN cache_expires_at > NOW() THEN 1 ELSE 0 END) as cached,
    ROUND(100.0 * SUM(CASE WHEN cache_expires_at > NOW() THEN 1 ELSE 0 END) / COUNT(*), 2) as cache_hit_rate_percent
FROM meetings;
```

---

## Contact Information

- Vercel Dashboard: https://vercel.com/dashboard
- Google Cloud Console: https://console.cloud.google.com
- Database Management: `vercel postgres connect`

---

## Quick Links

- API Documentation: `API_DOCUMENTATION.md`
- Setup Guide: `SETUP_GUIDE.md`
- Multi-User README: `MULTI_USER_README.md`
- This File: `ADMIN_QUICK_REFERENCE.md`
