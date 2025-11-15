# Context Layer API - Integration Examples

This directory contains example code for integrating the Context Layer API into your applications.

## Available Examples

### JavaScript/Node.js Example
**File:** `javascript_example.js`

Includes:
- Basic fetch API usage
- Axios-based client class
- React hooks integration
- Error handling
- Context-based translation improvements

### Python Example
**File:** `python_example.py`

Includes:
- Simple function approach
- Object-oriented client class
- Async/await support (aiohttp)
- Integration with Google Translate
- Caching wrapper
- Enhanced error handling

## Quick Start

### JavaScript/Node.js

```bash
# Install dependencies
npm install axios  # Optional, for axios example

# Set your API key
export API_KEY='ctxl_your_api_key_here'

# Run example
node javascript_example.js
```

**Basic Usage:**

```javascript
const { ContextLayerClient } = require('./javascript_example');

const client = new ContextLayerClient('ctxl_your_api_key');

// Get meetings
const meetings = await client.getMeetings(5);

// Get context for a meeting
const context = await client.getMeetingContext(meetings[0].id);

// Use context for translation
console.log('Industry:', context.translation_hints.industry);
console.log('Ambiguous terms:', context.translation_hints.ambiguous_terms);
```

### Python

```bash
# Install dependencies
pip install requests aiohttp  # aiohttp is optional for async

# Set your API key
export API_KEY='ctxl_your_api_key_here'

# Run example
python python_example.py
```

**Basic Usage:**

```python
from python_example import ContextLayerClient

client = ContextLayerClient('ctxl_your_api_key')

# Get meetings
meetings = client.get_meetings(5)

# Get context
context = client.get_meeting_context(meetings[0].id)

# Use context
print('Industry:', context.translation_hints['industry'])
print('Key terms:', context.key_terms)
```

## Common Integration Patterns

### Pattern 1: Pre-meeting Translation Prep

```python
# Before a meeting, fetch context to prepare translators
meeting_id = 'upcoming_meeting_id'
context = client.get_meeting_context(meeting_id, enhance=True)

# Brief translator on key terms and industry
print(f"Meeting: {context.title}")
print(f"Industry: {context.translation_hints['industry']}")
print(f"Key terms to know: {', '.join(context.key_terms)}")
```

### Pattern 2: Real-time Translation Enhancement

```javascript
// During translation, find relevant context
async function enhancedTranslate(text, targetLang) {
  // Find relevant meeting context
  const context = await client.findRelevantContext(text);

  if (context) {
    // Add context to translation prompt
    const enhancedPrompt = {
      text: text,
      context: context.translation_hints,
      ambiguous_terms: context.translation_hints.ambiguous_terms
    };

    // Call your translation API with enhanced prompt
    return await yourTranslationAPI(enhancedPrompt);
  }

  // Fall back to regular translation
  return await yourTranslationAPI(text);
}
```

### Pattern 3: Batch Processing

```python
# Process multiple meetings at once
async def process_multiple_meetings():
    client = AsyncContextLayerClient('your_api_key')

    # Fetch all contexts in parallel
    meetings_with_context = await client.get_meetings_with_context(10)

    for meeting, context in meetings_with_context:
        print(f"Meeting: {meeting['title']}")
        print(f"Risk level: {meeting['risk_level']}")
        # Prepare translation materials based on context
```

### Pattern 4: Caching for Performance

```python
# Use cached client to reduce API calls
client = CachedContextLayerClient('your_api_key')

# First call hits API
context1 = client.get_meeting_context('meeting_id')

# Second call within 1 hour uses cache
context2 = client.get_meeting_context('meeting_id')  # Cached!
```

## Error Handling Best Practices

### JavaScript

```javascript
try {
  const meetings = await client.getMeetings();
} catch (error) {
  if (error.statusCode === 401) {
    console.error('Invalid API key');
  } else if (error.statusCode === 429) {
    console.error('Rate limit exceeded');
    // Wait and retry
  } else {
    console.error('API error:', error.message);
  }
}
```

### Python

```python
try:
    meetings = client.get_meetings()
except AuthenticationError:
    print('Invalid API key')
except RateLimitError:
    print('Rate limit exceeded - wait before retrying')
    time.sleep(60)  # Wait 1 minute
except ContextLayerError as e:
    print(f'API error: {e}')
```

## Rate Limiting

Default rate limits:
- **100 requests per hour**
- **1,000 requests per day**

### Handling Rate Limits

```javascript
// Implement exponential backoff
async function fetchWithRetry(fetchFn, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await fetchFn();
    } catch (error) {
      if (error.statusCode === 429 && i < maxRetries - 1) {
        const delay = Math.pow(2, i) * 1000; // 1s, 2s, 4s
        await new Promise(resolve => setTimeout(resolve, delay));
      } else {
        throw error;
      }
    }
  }
}

// Usage
const meetings = await fetchWithRetry(() => client.getMeetings());
```

## Response Caching

### Client-side Caching

```javascript
class CachedClient extends ContextLayerClient {
  constructor(apiKey) {
    super(apiKey);
    this.cache = new Map();
    this.cacheDuration = 60 * 60 * 1000; // 1 hour
  }

  async getMeetingContext(meetingId, enhance = false) {
    const cacheKey = `${meetingId}:${enhance}`;
    const cached = this.cache.get(cacheKey);

    if (cached && Date.now() - cached.timestamp < this.cacheDuration) {
      return cached.data;
    }

    const data = await super.getMeetingContext(meetingId, enhance);

    this.cache.set(cacheKey, {
      data: data,
      timestamp: Date.now()
    });

    return data;
  }
}
```

## Testing

### Mock Client for Testing

```python
class MockContextLayerClient:
    """Mock client for testing without API calls"""

    def get_meetings(self, limit=10):
        return [
            {
                'id': 'test_meeting_1',
                'title': 'Test Meeting',
                'date_time': '2025-01-15T10:00:00Z',
                'attendee_count': 3,
                'risk_level': 'low'
            }
        ]

    def get_meeting_context(self, meeting_id, enhance=False):
        return {
            'meeting_id': meeting_id,
            'title': 'Test Meeting',
            'topics': ['Testing', 'Development'],
            'key_terms': ['API', 'integration'],
            'translation_hints': {
                'industry': 'software',
                'formality': 'casual',
                'ambiguous_terms': {}
            }
        }

# Use in tests
def test_translation_with_context():
    client = MockContextLayerClient()
    context = client.get_meeting_context('test_meeting_1')
    assert context['translation_hints']['industry'] == 'software'
```

## Environment Variables

Both examples support environment variables:

```bash
# .env file
API_KEY=ctxl_your_api_key_here
API_BASE_URL=https://your-api.vercel.app
```

Load in JavaScript:
```javascript
require('dotenv').config();
const API_KEY = process.env.API_KEY;
```

Load in Python:
```python
from dotenv import load_dotenv
import os

load_dotenv()
API_KEY = os.getenv('API_KEY')
```

## Production Considerations

### 1. API Key Security

- **Never commit API keys** to version control
- Use environment variables or secret management
- Rotate keys periodically
- Use different keys for dev/staging/production

### 2. Error Handling

- Implement retry logic with exponential backoff
- Handle rate limits gracefully
- Log errors for debugging
- Provide fallback behavior when API is unavailable

### 3. Performance

- Cache responses when appropriate
- Use async/parallel requests when possible
- Batch requests to minimize API calls
- Monitor API usage to stay within rate limits

### 4. Monitoring

```python
# Log API usage
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LoggingContextLayerClient(ContextLayerClient):
    def get_meetings(self, limit=10):
        logger.info(f'Fetching {limit} meetings')
        start = time.time()

        try:
            result = super().get_meetings(limit)
            logger.info(f'Fetched {len(result)} meetings in {time.time() - start:.2f}s')
            return result
        except Exception as e:
            logger.error(f'Error fetching meetings: {e}')
            raise
```

## Support

For questions or issues:
- See main documentation: `../API_DOCUMENTATION.md`
- Check setup guide: `../SETUP_GUIDE.md`
- Report issues: [GitHub Issues]

## Contributing

Feel free to submit additional examples or improvements!
