# 🚀 Getting Started Guide

## For Friends Using This Repository

### What You Need

1. **Dedalus Labs API Key** - Get from [dedaluslabs.ai](https://dedaluslabs.ai)
2. **Google Cloud credentials** - Free setup at [console.cloud.google.com](https://console.cloud.google.com)

### 5-Minute Setup

1. **Clone and Install**

   ```bash
   git clone https://github.com/Jsjk112344/vibe25-tokyo.git
   cd vibe25-tokyo/context-layer
   python setup.py
   ```

2. **Add Your API Key**

   ```bash
   # Copy the example file
   cp .env.example .env

   # Edit .env and replace with your key:
   # DEDALUS_API_KEY=your_actual_api_key_here
   ```

3. **Add Google Credentials**

   - Download `credentials.json` from Google Cloud Console
   - Place it in the `context-layer` folder

4. **Test & Run**

   ```bash
   # Activate virtual environment
   # Windows: venv\Scripts\activate
   # Mac/Linux: source venv/bin/activate

   # Test connection
   python test_dedalus.py

   # Start API server
   python vercel_api.py
   ```

### API Usage

Once running, visit `http://localhost:5000/health` to confirm it's working.

**Analyze Meeting Context:**

```bash
curl -X POST http://localhost:5000/analyze-meeting \
  -H "Content-Type: application/json" \
  -d '{"meeting_query":"team standup","user_email":"your@email.com"}'
```

### Troubleshooting

- **Python version**: Make sure you have Python 3.8+
- **Virtual environment**: Always activate it before running commands
- **Credentials**: Make sure both `.env` and `credentials.json` are in the right place

Need help? Check the main README.md file!
