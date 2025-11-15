// javascript_example.js - Example integration for JavaScript/Node.js developers

/**
 * Context Layer API Integration Example
 *
 * This example shows how to integrate the Context Layer API into your
 * JavaScript/Node.js application for improved translation accuracy.
 */

const API_BASE_URL = 'https://your-api.vercel.app';
const API_KEY = 'ctxl_your_api_key_here';

// =============================================================================
// OPTION 1: Using Fetch API (Browser or Node.js with node-fetch)
// =============================================================================

/**
 * Get list of upcoming meetings
 */
async function getMeetings(limit = 10) {
  const response = await fetch(`${API_BASE_URL}/api/meetings?limit=${limit}`, {
    headers: {
      'Authorization': `Bearer ${API_KEY}`
    }
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }

  const data = await response.json();
  return data.meetings;
}

/**
 * Get context for a specific meeting
 */
async function getMeetingContext(meetingId, enhance = false) {
  const url = `${API_BASE_URL}/api/meeting-context/${meetingId}${enhance ? '?enhance=true' : ''}`;

  const response = await fetch(url, {
    headers: {
      'Authorization': `Bearer ${API_KEY}`
    }
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }

  const data = await response.json();
  return data.context;
}

/**
 * Use context to improve translation
 */
async function translateWithContext(text, meetingId, targetLanguage = 'es') {
  // Step 1: Get meeting context
  const context = await getMeetingContext(meetingId);

  // Step 2: Build translation prompt with context
  const translationPrompt = buildContextualPrompt(text, context, targetLanguage);

  // Step 3: Call your translation API with enhanced prompt
  // (Replace with your actual translation API call)
  const translation = await yourTranslationAPI(translationPrompt);

  return {
    original: text,
    translated: translation,
    context_applied: {
      industry: context.translation_hints.industry,
      formality: context.translation_hints.formality,
      ambiguous_terms_resolved: Object.keys(context.translation_hints.ambiguous_terms || {})
    }
  };
}

/**
 * Build a contextual translation prompt
 */
function buildContextualPrompt(text, context, targetLanguage) {
  const hints = context.translation_hints;

  return {
    text: text,
    target_language: targetLanguage,
    context: {
      meeting_topic: context.title,
      industry: hints.industry,
      formality_level: hints.formality,
      key_terms: context.key_terms,
      ambiguous_terms: hints.ambiguous_terms,
      cultural_context: hints.cultural_context
    },
    instructions: `
      Translate this text to ${targetLanguage} considering:
      - Industry: ${hints.industry}
      - Formality: ${hints.formality}
      - Cultural context: ${hints.cultural_context}
      - Disambiguate: ${JSON.stringify(hints.ambiguous_terms)}
    `
  };
}

// =============================================================================
// OPTION 2: Using Axios (More features)
// =============================================================================

// Install: npm install axios

const axios = require('axios');

class ContextLayerClient {
  constructor(apiKey, baseURL = 'https://your-api.vercel.app') {
    this.apiKey = apiKey;
    this.baseURL = baseURL;

    this.client = axios.create({
      baseURL: this.baseURL,
      headers: {
        'Authorization': `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json'
      },
      timeout: 30000 // 30 seconds
    });
  }

  /**
   * Get upcoming meetings
   */
  async getMeetings(limit = 10) {
    const response = await this.client.get('/api/meetings', {
      params: { limit }
    });
    return response.data.meetings;
  }

  /**
   * Get meeting context
   */
  async getMeetingContext(meetingId, enhance = false) {
    const response = await this.client.get(`/api/meeting-context/${meetingId}`, {
      params: { enhance }
    });
    return response.data.context;
  }

  /**
   * Get meetings with full context (convenience method)
   */
  async getMeetingsWithContext(limit = 5) {
    const meetings = await this.getMeetings(limit);

    const meetingsWithContext = await Promise.all(
      meetings.map(async (meeting) => {
        const context = await this.getMeetingContext(meeting.id);
        return { ...meeting, context };
      })
    );

    return meetingsWithContext;
  }

  /**
   * Find best meeting context for a given text
   */
  async findRelevantContext(text, limit = 10) {
    const meetings = await this.getMeetings(limit);

    // Score meetings based on keyword overlap
    const scoredMeetings = meetings.map(meeting => {
      const keywords = text.toLowerCase().split(/\s+/);
      const titleWords = meeting.title.toLowerCase().split(/\s+/);

      const overlap = keywords.filter(k => titleWords.some(t => t.includes(k))).length;

      return {
        ...meeting,
        relevance_score: overlap
      };
    });

    // Sort by relevance
    scoredMeetings.sort((a, b) => b.relevance_score - a.relevance_score);

    // Return context for most relevant meeting
    if (scoredMeetings.length > 0 && scoredMeetings[0].relevance_score > 0) {
      const context = await this.getMeetingContext(scoredMeetings[0].id);
      return context;
    }

    return null;
  }
}

// =============================================================================
// USAGE EXAMPLES
// =============================================================================

async function exampleUsage() {
  const client = new ContextLayerClient('ctxl_your_api_key_here');

  try {
    // Example 1: List meetings
    console.log('Fetching meetings...');
    const meetings = await client.getMeetings(5);
    console.log(`Found ${meetings.length} meetings`);
    meetings.forEach(m => console.log(`  - ${m.title}`));

    // Example 2: Get context for specific meeting
    if (meetings.length > 0) {
      console.log('\nFetching context for first meeting...');
      const context = await client.getMeetingContext(meetings[0].id);
      console.log('Context:', {
        topics: context.topics,
        key_terms: context.key_terms,
        industry: context.translation_hints.industry
      });
    }

    // Example 3: Find relevant context for text
    const textToTranslate = "Send me the text about the SMS feature";
    console.log(`\nFinding context for: "${textToTranslate}"`);

    const relevantContext = await client.findRelevantContext(textToTranslate);

    if (relevantContext) {
      console.log('Found relevant meeting context:');
      console.log(`  Meeting: ${relevantContext.title}`);
      console.log(`  Industry: ${relevantContext.translation_hints.industry}`);
      console.log(`  Ambiguous terms:`, relevantContext.translation_hints.ambiguous_terms);
    }

  } catch (error) {
    console.error('Error:', error.message);
  }
}

// =============================================================================
// REACT INTEGRATION EXAMPLE
// =============================================================================

// For React applications

import { useState, useEffect } from 'react';

function useMeetingContext(meetingId) {
  const [context, setContext] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchContext() {
      try {
        const client = new ContextLayerClient(process.env.REACT_APP_API_KEY);
        const data = await client.getMeetingContext(meetingId);
        setContext(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    if (meetingId) {
      fetchContext();
    }
  }, [meetingId]);

  return { context, loading, error };
}

// Usage in a React component:
function TranslationComponent({ meetingId, text }) {
  const { context, loading, error } = useMeetingContext(meetingId);

  if (loading) return <div>Loading context...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!context) return null;

  return (
    <div>
      <h3>Translation Context</h3>
      <p><strong>Meeting:</strong> {context.title}</p>
      <p><strong>Industry:</strong> {context.translation_hints.industry}</p>
      <p><strong>Formality:</strong> {context.translation_hints.formality}</p>

      <h4>Key Terms:</h4>
      <ul>
        {context.key_terms.map((term, i) => (
          <li key={i}>{term}</li>
        ))}
      </ul>

      <h4>Ambiguous Terms:</h4>
      <ul>
        {Object.entries(context.translation_hints.ambiguous_terms || {}).map(([term, meaning]) => (
          <li key={term}>
            <strong>{term}:</strong> {meaning}
          </li>
        ))}
      </ul>
    </div>
  );
}

// =============================================================================
// ERROR HANDLING
// =============================================================================

class ContextLayerError extends Error {
  constructor(message, statusCode, response) {
    super(message);
    this.statusCode = statusCode;
    this.response = response;
  }
}

// Enhanced client with better error handling
class EnhancedContextLayerClient extends ContextLayerClient {
  async getMeetings(limit = 10) {
    try {
      return await super.getMeetings(limit);
    } catch (error) {
      if (error.response) {
        // API returned an error
        if (error.response.status === 401) {
          throw new ContextLayerError('Invalid API key', 401, error.response.data);
        } else if (error.response.status === 429) {
          throw new ContextLayerError('Rate limit exceeded', 429, error.response.data);
        } else {
          throw new ContextLayerError(
            error.response.data.error || 'API error',
            error.response.status,
            error.response.data
          );
        }
      } else if (error.request) {
        // Request was made but no response
        throw new ContextLayerError('Network error - no response from API', 0, null);
      } else {
        // Something else happened
        throw new ContextLayerError(error.message, 0, null);
      }
    }
  }
}

// =============================================================================
// EXPORT
// =============================================================================

module.exports = {
  ContextLayerClient,
  EnhancedContextLayerClient,
  getMeetings,
  getMeetingContext,
  translateWithContext,
  buildContextualPrompt,
  useMeetingContext // For React
};
