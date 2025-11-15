# 🚀 Context Layer - AI Meeting Context Extraction

Extract real-time context from your meetings using Dedalus Labs AI and Google APIs to prevent translation errors and enhance communication quality.

## ⚡ Quick Setup for Friends

### 1. Clone this repository

```bash
git clone https://github.com/Jsjk112344/vibe25-tokyo.git
cd vibe25-tokyo/context-layer
```

### 2. Install Python dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 3. Add your credentials

**Step A: Get Dedalus Labs API Key**

- Get your API key from [Dedalus Labs](https://dedaluslabs.ai)
- Copy `.env.example` to `.env`
- Replace `your_dedalus_api_key_here` with your actual key

**Step B: Set up Google API credentials**

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable these APIs:
   - Gmail API
   - Google Calendar API
   - Google Docs API
4. Create OAuth 2.0 credentials
5. Download the JSON file
6. Rename it to `credentials.json` and put it in this folder

### 4. Run the system

```bash
# Test the connection
python test_dedalus.py

# Start the API server
python vercel_api.py
```

That's it! The API will be available at `http://localhost:5000`

## 🧪 Testing

### Test Endpoints

```bash
# Health check
curl http://localhost:5000/health

# Analyze a meeting
curl -X POST http://localhost:5000/analyze-meeting \
  -H "Content-Type: application/json" \
  -d '{"meeting_query":"team standup","user_email":"your@email.com"}'
```

## � Essential Files

- `vercel_api.py` - Main API server
- `context_extractor.py` - Google APIs integration
- `meeting_selector.py` - Smart email search
- `test_dedalus.py` - Test your setup
- `credentials.json` - Your Google API credentials (you create this)
- `.env` - Your Dedalus API key (you create this)
  # Windows
  venv\Scripts\activate
  # macOS/Linux
  source venv/bin/activate
  ```

  ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   ```bash
   # Create .env file
   DEDALUS_API_KEY=your_dedalus_api_key_here
   ```

5. **Set up Google API credentials**
   - Download `credentials.json` from Google Cloud Console
   - Place in project root directory

### Local Development

```bash
python vercel_api.py
```

The API will be available at `http://localhost:5000`

## 🧪 Testing

### Test Dedalus Connection

```bash
python test_dedalus.py
```

### Test Google API Integration

```bash
python context_extractor.py
```

### Test Enhanced Email Search

```bash
python meeting_selector.py
```

### Test Production API

```bash
# Start local server
python vercel_api.py

# Test endpoints
curl http://localhost:5000/health
curl -X POST http://localhost:5000/analyze-meeting \
  -H "Content-Type: application/json" \
  -d '{"meeting_query":"Q4 planning","user_email":"user@example.com"}'
```

## � API Endpoints

### GET `/health`

Health check endpoint

### POST `/analyze-meeting`

Analyze meeting context from Google data

**Request Body:**

```json
{
  "meeting_query": "Q4 planning meeting",
  "user_email": "user@example.com"
}
```

### POST `/translation-preview`

Get AI-enhanced translation with context

**Request Body:**

```json
{
  "text": "Text to translate",
  "target_language": "Spanish",
  "context": "Meeting context information"
}
```

## 🔧 Configuration

### Environment Variables

| Variable          | Description               | Required |
| ----------------- | ------------------------- | -------- |
| `DEDALUS_API_KEY` | Your Dedalus Labs API key | Yes      |

### Google API Setup

1. Create a Google Cloud Project
2. Enable Calendar, Gmail, and Docs APIs
3. Create OAuth 2.0 credentials
4. Download `credentials.json`

## 🛠️ Development

### Project Structure

```
context-layer/
├── vercel_api.py           # Production Flask API
├── context_extractor.py    # Google APIs integration
├── meeting_selector.py     # Enhanced email search
├── test_dedalus.py        # Basic connection testing
├── requirements.txt        # Python dependencies
├── javascript_integration.js # Frontend examples
└── .env                   # Environment variables (not in repo)
```

## 🌐 Production Deployment

### Vercel (Current)

Live at: `https://context-layer-jpwe1fw0c-justins-projects-5de2b821.vercel.app`

```bash
vercel --prod
```

### Environment Variables in Production

Set these in your deployment platform:

- `DEDALUS_API_KEY`

## 🤝 Integration Examples

### React Integration

```javascript
const analyzeContext = async (meetingQuery, userEmail) => {
  const response = await fetch("/analyze-meeting", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      meeting_query: meetingQuery,
      user_email: userEmail,
    }),
  });
  return response.json();
};
```

### Vue.js Integration

```javascript
methods: {
  async getTranslationPreview(text, language, context) {
    const response = await fetch('/translation-preview', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, target_language: language, context })
    });
    return response.json();
  }
}
```

## 💡 Real-World Example

**Meeting Context Extracted:**

```json
{
  "success": true,
  "meeting_info": {
    "title": "Q4 SMS Feature Launch",
    "topics": [
      "SMS implementation",
      "Text notifications",
      "Mobile integration"
    ],
    "key_terms": ["text message", "SMS", "notification", "mobile"],
    "context_summary": "Engineering meeting about SMS text messaging feature launch",
    "translation_hints": {
      "industry": "software",
      "formality": "casual",
      "ambiguous_terms": {
        "text": "Refers to 'text message' or 'SMS', not generic text content"
      }
    }
  },
  "emails_found": 2,
  "documents_analyzed": 1
}
```

**Translation Improvement:**

- ❌ "Send me the text" → "Envíame el sexo" (wrong - generic translation)
- ✅ "Send me the text" → "Envíame el mensaje de texto" (correct - with context)

## 📊 Performance Metrics

- **Email Search Enhancement**: 100% improvement (1 → 2+ relevant emails found)
- **Search Term Generation**: 16 intelligent terms vs basic keyword matching
- **API Response Time**: Sub-second for most operations
- **Context Accuracy**: High-quality meeting context extraction from real Google data

## 🔐 Security

- API keys and credentials excluded from version control via `.gitignore`
- CORS configured for secure cross-origin requests
- Input validation and comprehensive error handling
- OAuth flow for secure Google API access
- Environment-based configuration for different deployment stages

## 🐛 Troubleshooting

### Common Issues

1. **Gmail API maxResults=0 Error**: Fixed with safe calculation (min 1, max 10)
2. **Dedalus Balance Issues**: Check API key balance and usage limits
3. **Google OAuth Token Expiry**: Re-run authentication flow
4. **UTF-16 Encoding**: Ensure `.env` file is saved as UTF-8

## 📄 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

---

**Built with ❤️ using Dedalus Labs AI and Google APIs**
