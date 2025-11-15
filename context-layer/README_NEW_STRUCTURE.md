# Context Layer API - Project Structure Guide

## 📁 New Directory Structure

The project has been reorganized for better maintainability and clarity:

```
context-layer/
├── api/                          # API endpoints
│   ├── vercel_api.py            # V1 API (demo/legacy)
│   └── vercel_api_v2.py         # V2 API (multi-user production)
│
├── backend/                      # Backend logic and database
│   ├── models.py                # Database models (SQLAlchemy)
│   ├── auth.py                  # Authentication middleware
│   ├── user_context_extractor.py # User-specific context extraction
│   ├── context_extractor.py     # Original single-user extraction
│   └── meeting_selector.py      # Meeting selector logic
│
├── scripts/                      # Utility scripts
│   ├── admin_cli.py             # Admin CLI tool
│   ├── init_database.py         # Database initialization
│   └── setup.py                 # Setup script
│
├── ui/                          # **NEW** Mock testing UI
│   ├── index.html               # Main dashboard
│   ├── css/
│   │   └── styles.css           # Styling
│   └── js/
│       ├── api-client.js        # API client library
│       └── app.js               # Application logic
│
├── docs/                        # Documentation
│   ├── API_DOCUMENTATION.md
│   ├── SETUP_GUIDE.md
│   ├── MULTI_USER_README.md
│   ├── ADMIN_QUICK_REFERENCE.md
│   ├── DEPLOYMENT_CHECKLIST.md
│   └── V2_IMPLEMENTATION_SUMMARY.md
│
├── examples/                    # Integration examples
│   ├── javascript_example.js
│   ├── python_example.py
│   └── README.md
│
├── .env.example                 # Environment variables template
├── .gitignore
├── requirements.txt
├── vercel.json                  # Deployment configuration
└── README_NEW_STRUCTURE.md      # This file
```

---

## 🎨 Mock UI Testing Dashboard

### Overview

A complete web-based testing dashboard has been created to test all API endpoints without needing to write code or use curl commands.

### Features

✅ **Full API Coverage**
- Test all authentication endpoints
- User endpoints (OAuth token based)
- Developer API endpoints (API key based)
- Admin panel operations
- Health checks and API docs

✅ **Interactive Interface**
- Tabbed navigation
- Real-time results display
- JSON response viewer
- Token/API key management
- Meeting context visualization

✅ **Local Storage**
- Saves your tokens and API keys
- Remembers API base URL
- Persistent across sessions

### Accessing the UI

#### Local Development

1. **Start the API:**
   ```bash
   python api/vercel_api_v2.py
   ```

2. **Open the UI:**
   ```bash
   # Option 1: Direct file open
   open ui/index.html

   # Option 2: Use a simple HTTP server
   cd ui
   python -m http.server 8000
   # Then visit: http://localhost:8000
   ```

3. **Configure Base URL:**
   - Set to `http://localhost:5000` in the Authentication tab

#### Production

Visit: `https://your-deployment.vercel.app/ui/`

---

## 🚀 Quick Start Guide

### 1. Setup Development Environment

```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env

# Edit .env with your credentials
# (Google OAuth, Database URL, etc.)
```

### 2. Initialize Database

```bash
python scripts/init_database.py
```

### 3. Start the API

```bash
python api/vercel_api_v2.py
```

API will start at: `http://localhost:5000`

### 4. Open the Test UI

```bash
# Open ui/index.html in your browser
# Or use a local server:
cd ui
python -m http.server 8000
```

Dashboard will be at: `http://localhost:8000`

---

## 📊 Using the Mock UI

### Tab 1: Authentication 🔐

**Purpose:** Authenticate users and manage credentials

**Actions:**
1. Set API Base URL (default: `http://localhost:5000`)
2. Start OAuth Flow → Click the generated Google OAuth URL
3. Copy the user token from callback response
4. Paste token and save
5. Optionally save an API key for testing developer endpoints

### Tab 2: User Endpoints 👤

**Purpose:** Test user-specific endpoints (requires OAuth token)

**Actions:**
1. **Get My Meetings:**
   - Set limit (default: 10)
   - Click "Get My Meetings"
   - View meetings in a grid
   - Click any meeting to select it

2. **Get Meeting Context:**
   - Select a meeting (or paste meeting ID)
   - Optionally enable AI enhancement
   - Click "Get Meeting Context"
   - View detailed context with topics, key terms, translation hints

### Tab 3: Developer API 🔑

**Purpose:** Test developer API key functionality

**Actions:**
1. **Request API Key:**
   - Enter developer email
   - Enter app name and description
   - Click "Request API Key"
   - **Save the generated API key** (shown once)

2. **Get My API Keys:**
   - View all your API keys
   - Check status (active/pending/approved)

3. **Test API Key Endpoints:**
   - Use your API key to fetch meetings
   - Verify API key authentication works

### Tab 4: Admin Panel ⚙️

**Purpose:** Manage API keys and approvals (requires admin secret)

**Actions:**
1. Enter and save admin secret
2. **View Pending Keys:**
   - See all pending API key requests
   - View developer details
3. **Approve Keys:**
   - Enter key ID (or click from pending list)
   - Approve the key

### Tab 5: API Docs 📚

**Purpose:** View API documentation and health status

**Actions:**
1. Load API documentation
2. Check API health
3. View available endpoints and examples

---

## 🔧 Admin CLI Tool

Manage users and API keys from the command line:

```bash
# View all users
python scripts/admin_cli.py users list

# View pending API key requests
python scripts/admin_cli.py keys list --pending

# Approve an API key
python scripts/admin_cli.py keys approve <key_id>

# View statistics
python scripts/admin_cli.py stats

# Clean up old data
python scripts/admin_cli.py cleanup --days 30
```

---

## 📝 Import Path Updates

Due to the new structure, import statements have been updated:

### In `api/vercel_api_v2.py`:

```python
from backend.models import init_db, User, DeveloperAPIKey, Meeting
from backend.auth import require_api_key, require_user_auth
from backend.user_context_extractor import get_user_upcoming_meetings
```

### In `backend/auth.py`:

```python
from backend.models import validate_api_key, get_user_by_email
```

The API files automatically add the parent directory to the Python path, so imports work correctly.

---

## 🌐 Deployment

### Vercel Deployment

The `vercel.json` has been updated to support the new structure:

```json
{
  "builds": [{
    "src": "api/vercel_api_v2.py",
    "use": "@vercel/python"
  }],
  "routes": [
    {
      "src": "/ui/(.*)",
      "dest": "/ui/$1"
    },
    {
      "src": "/(.*)",
      "dest": "api/vercel_api_v2.py"
    }
  ]
}
```

This configuration:
- Serves the API from `api/vercel_api_v2.py`
- Serves the UI from `/ui/` path
- Routes all other requests to the API

### Deploy Command

```bash
vercel --prod
```

After deployment:
- API: `https://your-domain.vercel.app/api/...`
- UI: `https://your-domain.vercel.app/ui/`

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `API_DOCUMENTATION.md` | Complete API reference for developers |
| `SETUP_GUIDE.md` | Step-by-step deployment instructions |
| `MULTI_USER_README.md` | Architecture and multi-user workflows |
| `ADMIN_QUICK_REFERENCE.md` | Quick admin commands reference |
| `DEPLOYMENT_CHECKLIST.md` | Pre/post deployment checklist |
| `V2_IMPLEMENTATION_SUMMARY.md` | Full implementation summary |
| `README_NEW_STRUCTURE.md` | This file - project structure guide |

---

## 🔄 Migration from Old Structure

### What Changed

**Before:**
```
context-layer/
├── vercel_api_v2.py
├── models.py
├── auth.py
├── user_context_extractor.py
├── admin_cli.py
├── API_DOCUMENTATION.md
└── ...
```

**After:**
```
context-layer/
├── api/
│   └── vercel_api_v2.py
├── backend/
│   ├── models.py
│   ├── auth.py
│   └── user_context_extractor.py
├── scripts/
│   └── admin_cli.py
├── docs/
│   └── API_DOCUMENTATION.md
└── ui/               # NEW!
    ├── index.html
    ├── css/
    └── js/
```

### Benefits

✅ **Better Organization** - Clear separation of concerns
✅ **Easier Navigation** - Find files quickly
✅ **Scalable Structure** - Easy to add new features
✅ **Testing UI** - No need for curl or Postman
✅ **Professional** - Industry-standard project layout

---

## 🧪 Testing Workflow

### 1. Test Authentication

```
UI → Authentication Tab
1. Start OAuth Flow
2. Authorize with Google
3. Copy token
4. Save token
5. Check auth status
```

### 2. Test User Endpoints

```
UI → User Endpoints Tab
1. Get my meetings (uses saved token)
2. Select a meeting
3. Get meeting context
4. View topics, key terms, translation hints
```

### 3. Test Developer Flow

```
UI → Developer API Tab
1. Request API key
2. Save the generated key
UI → Admin Panel Tab
3. Approve the key (as admin)
UI → Developer API Tab
4. Test API key endpoints
```

### 4. Verify Everything

```
UI → API Docs Tab
1. Check API health
2. View API documentation
```

---

## 🎯 Common Tasks

### Add a New Endpoint

1. **Add route in `api/vercel_api_v2.py`:**
   ```python
   @app.route('/api/my-endpoint', methods=['GET'])
   @require_api_key  # or @require_user_auth
   def my_endpoint():
       # Implementation
       return jsonify({'success': True})
   ```

2. **Add method in `ui/js/api-client.js`:**
   ```javascript
   async myEndpoint() {
       return await this.request('/api/my-endpoint', {
           headers: {
               'Authorization': `Bearer ${this.apiKey}`
           }
       });
   }
   ```

3. **Add UI button in `ui/index.html`:**
   ```html
   <button id="btnMyEndpoint" class="btn btn-primary">
       Test My Endpoint
   </button>
   <div id="myEndpointResult" class="result-box"></div>
   ```

4. **Add event listener in `ui/js/app.js`:**
   ```javascript
   document.getElementById('btnMyEndpoint').addEventListener('click', async () => {
       const result = await apiClient.myEndpoint();
       displayResult('myEndpointResult', result, 'Endpoint tested');
   });
   ```

### Add a New Database Model

1. **Define model in `backend/models.py`:**
   ```python
   class MyModel(Base):
       __tablename__ = 'my_table'
       id = Column(String(36), primary_key=True)
       # ... fields
   ```

2. **Run database init:**
   ```bash
   python scripts/init_database.py
   ```

---

## 🐛 Troubleshooting

### UI Can't Connect to API

**Problem:** CORS errors or connection refused

**Solution:**
1. Check API is running: `http://localhost:5000/api/health`
2. Verify base URL in UI matches API port
3. Check CORS is enabled in `vercel_api_v2.py`

### Import Errors

**Problem:** `ModuleNotFoundError: No module named 'backend'`

**Solution:**
1. Ensure you're running from the project root
2. Check `sys.path` is being set correctly in API files
3. Verify directory structure is correct

### UI Not Loading

**Problem:** Blank page or 404

**Solution:**
1. Use a proper HTTP server (not just opening the file)
2. Check browser console for errors
3. Verify all JS/CSS files are in correct locations

---

## 📖 Additional Resources

- **API Testing:** Use the mock UI at `/ui/`
- **Integration Examples:** See `examples/` directory
- **Full Documentation:** See `docs/` directory
- **Admin Tasks:** Use `scripts/admin_cli.py`

---

## 🎉 Summary

You now have:

✅ **Organized project structure** with clear separation
✅ **Mock UI** for testing all API endpoints
✅ **Admin CLI** for command-line management
✅ **Complete documentation** in the `docs/` folder
✅ **Integration examples** for developers
✅ **Deployment-ready** Vercel configuration

**Next Steps:**

1. Open `ui/index.html` and start testing
2. Follow `docs/SETUP_GUIDE.md` for deployment
3. Share `docs/API_DOCUMENTATION.md` with developers

---

**Version:** 2.0.0
**Last Updated:** 2025-01-15
