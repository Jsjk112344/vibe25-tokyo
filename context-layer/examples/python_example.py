#!/usr/bin/env python3
# python_example.py - Example integration for Python developers

"""
Context Layer API Integration Example for Python

This example shows how to integrate the Context Layer API into your
Python application for improved translation accuracy.
"""

import requests
from typing import List, Dict, Optional
from dataclasses import dataclass
import os


# =============================================================================
# SIMPLE FUNCTIONS APPROACH
# =============================================================================

API_BASE_URL = 'https://your-api.vercel.app'
API_KEY = 'ctxl_your_api_key_here'


def get_meetings(api_key: str = API_KEY, limit: int = 10) -> List[Dict]:
    """Get list of upcoming meetings"""
    headers = {
        'Authorization': f'Bearer {api_key}'
    }

    response = requests.get(
        f'{API_BASE_URL}/api/meetings',
        headers=headers,
        params={'limit': limit}
    )

    response.raise_for_status()
    return response.json()['meetings']


def get_meeting_context(meeting_id: str, api_key: str = API_KEY, enhance: bool = False) -> Dict:
    """Get context for a specific meeting"""
    headers = {
        'Authorization': f'Bearer {api_key}'
    }

    params = {}
    if enhance:
        params['enhance'] = 'true'

    response = requests.get(
        f'{API_BASE_URL}/api/meeting-context/{meeting_id}',
        headers=headers,
        params=params
    )

    response.raise_for_status()
    return response.json()['context']


def translate_with_context(text: str, meeting_id: str, target_lang: str = 'es') -> Dict:
    """
    Translate text using meeting context to improve accuracy

    Args:
        text: Text to translate
        meeting_id: ID of relevant meeting
        target_lang: Target language code (e.g., 'es', 'fr', 'ja')

    Returns:
        Dictionary with translation and context metadata
    """
    # Get meeting context
    context = get_meeting_context(meeting_id)

    # Build contextual prompt
    translation_prompt = {
        'text': text,
        'target_language': target_lang,
        'context': {
            'meeting_topic': context['title'],
            'industry': context['translation_hints']['industry'],
            'formality': context['translation_hints']['formality'],
            'key_terms': context['key_terms'],
            'ambiguous_terms': context['translation_hints'].get('ambiguous_terms', {})
        }
    }

    # TODO: Call your translation API with enhanced prompt
    # translation = your_translation_api(translation_prompt)

    return {
        'original': text,
        'context_applied': {
            'industry': context['translation_hints']['industry'],
            'formality': context['translation_hints']['formality'],
            'ambiguous_terms_resolved': list(context['translation_hints'].get('ambiguous_terms', {}).keys())
        },
        'meeting_context': context
    }


# =============================================================================
# OBJECT-ORIENTED APPROACH
# =============================================================================

@dataclass
class Meeting:
    """Meeting data class"""
    id: str
    title: str
    date_time: str
    attendee_count: int
    risk_level: str
    preview: str


@dataclass
class MeetingContext:
    """Meeting context data class"""
    meeting_id: str
    title: str
    topics: List[str]
    key_terms: List[str]
    context_summary: str
    translation_hints: Dict
    email_insights: str
    attendee_count: int
    risk_level: str
    confidence: float
    document_count: int


class ContextLayerClient:
    """Client for Context Layer API"""

    def __init__(self, api_key: str, base_url: str = 'https://your-api.vercel.app'):
        self.api_key = api_key
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        })

    def get_meetings(self, limit: int = 10) -> List[Meeting]:
        """Get upcoming meetings"""
        response = self.session.get(
            f'{self.base_url}/api/meetings',
            params={'limit': limit}
        )
        response.raise_for_status()

        meetings_data = response.json()['meetings']
        return [Meeting(**m) for m in meetings_data]

    def get_meeting_context(self, meeting_id: str, enhance: bool = False) -> MeetingContext:
        """Get context for a specific meeting"""
        params = {'enhance': 'true'} if enhance else {}

        response = self.session.get(
            f'{self.base_url}/api/meeting-context/{meeting_id}',
            params=params
        )
        response.raise_for_status()

        context_data = response.json()['context']
        return MeetingContext(**context_data)

    def get_meetings_with_context(self, limit: int = 5) -> List[tuple]:
        """Get meetings with their full context"""
        meetings = self.get_meetings(limit)

        results = []
        for meeting in meetings:
            context = self.get_meeting_context(meeting.id)
            results.append((meeting, context))

        return results

    def find_relevant_context(self, text: str, limit: int = 10) -> Optional[MeetingContext]:
        """
        Find the most relevant meeting context for given text

        Uses keyword matching to score meetings by relevance
        """
        meetings = self.get_meetings(limit)

        # Score meetings based on keyword overlap
        text_keywords = set(text.lower().split())

        best_match = None
        best_score = 0

        for meeting in meetings:
            title_keywords = set(meeting.title.lower().split())
            overlap = len(text_keywords & title_keywords)

            if overlap > best_score:
                best_score = overlap
                best_match = meeting

        if best_match and best_score > 0:
            return self.get_meeting_context(best_match.id)

        return None

    def health_check(self) -> Dict:
        """Check API health"""
        response = self.session.get(f'{self.base_url}/api/health')
        response.raise_for_status()
        return response.json()


# =============================================================================
# ASYNC VERSION (using aiohttp)
# =============================================================================

# Install: pip install aiohttp

import aiohttp
import asyncio


class AsyncContextLayerClient:
    """Async client for Context Layer API"""

    def __init__(self, api_key: str, base_url: str = 'https://your-api.vercel.app'):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }

    async def get_meetings(self, limit: int = 10) -> List[Dict]:
        """Get upcoming meetings (async)"""
        async with aiohttp.ClientSession(headers=self.headers) as session:
            async with session.get(
                f'{self.base_url}/api/meetings',
                params={'limit': limit}
            ) as response:
                response.raise_for_status()
                data = await response.json()
                return data['meetings']

    async def get_meeting_context(self, meeting_id: str, enhance: bool = False) -> Dict:
        """Get meeting context (async)"""
        params = {'enhance': 'true'} if enhance else {}

        async with aiohttp.ClientSession(headers=self.headers) as session:
            async with session.get(
                f'{self.base_url}/api/meeting-context/{meeting_id}',
                params=params
            ) as response:
                response.raise_for_status()
                data = await response.json()
                return data['context']

    async def get_meetings_with_context(self, limit: int = 5) -> List[tuple]:
        """Get meetings with context (async, parallel)"""
        meetings = await self.get_meetings(limit)

        # Fetch all contexts in parallel
        tasks = [self.get_meeting_context(m['id']) for m in meetings]
        contexts = await asyncio.gather(*tasks)

        return list(zip(meetings, contexts))


# =============================================================================
# USAGE EXAMPLES
# =============================================================================

def example_usage():
    """Example usage of the Context Layer API"""

    # Create client
    client = ContextLayerClient('ctxl_your_api_key_here')

    # Example 1: List meetings
    print('Fetching meetings...')
    meetings = client.get_meetings(5)
    print(f'Found {len(meetings)} meetings:')
    for meeting in meetings:
        print(f'  - {meeting.title}')

    # Example 2: Get context for specific meeting
    if meetings:
        print(f'\nFetching context for: {meetings[0].title}')
        context = client.get_meeting_context(meetings[0].id)

        print(f'Topics: {context.topics}')
        print(f'Key terms: {context.key_terms}')
        print(f'Industry: {context.translation_hints["industry"]}')
        print(f'Formality: {context.translation_hints["formality"]}')

        # Example 3: Use context for translation
        text_to_translate = "Send me the text about the SMS feature"
        print(f'\nTranslating: "{text_to_translate}"')

        # Get ambiguous terms from context
        ambiguous_terms = context.translation_hints.get('ambiguous_terms', {})
        print(f'Ambiguous terms to clarify: {ambiguous_terms}')

        # Build translation prompt with context
        prompt = f"""
        Translate to Spanish:
        "{text_to_translate}"

        Context:
        - Meeting: {context.title}
        - Industry: {context.translation_hints['industry']}
        - Formality: {context.translation_hints['formality']}
        - "text" means: {ambiguous_terms.get('text', 'generic text')}
        """

        print(f'Enhanced prompt:\n{prompt}')


async def async_example_usage():
    """Async example usage"""
    client = AsyncContextLayerClient('ctxl_your_api_key_here')

    # Fetch meetings and contexts in parallel
    print('Fetching meetings with contexts (parallel)...')
    meetings_with_contexts = await client.get_meetings_with_context(3)

    for meeting, context in meetings_with_contexts:
        print(f"\nMeeting: {meeting['title']}")
        print(f"  Topics: {context['topics']}")
        print(f"  Industry: {context['translation_hints']['industry']}")


# =============================================================================
# INTEGRATION WITH POPULAR TRANSLATION LIBRARIES
# =============================================================================

def integrate_with_google_translate():
    """Example integration with Google Translate API"""
    from google.cloud import translate_v2 as translate

    # Initialize clients
    context_client = ContextLayerClient('ctxl_your_api_key_here')
    translate_client = translate.Client()

    def contextual_translate(text: str, meeting_id: str, target_lang: str = 'es') -> str:
        """Translate with context"""
        # Get context
        context = context_client.get_meeting_context(meeting_id)

        # Add context as glossary or hints
        glossary = context.translation_hints.get('ambiguous_terms', {})

        # Build enhanced text with clarifications
        enhanced_text = text
        for term, meaning in glossary.items():
            if term.lower() in text.lower():
                enhanced_text = enhanced_text.replace(
                    term,
                    f"{term} ({meaning})"
                )

        # Translate
        result = translate_client.translate(
            enhanced_text,
            target_language=target_lang
        )

        return result['translatedText']


# =============================================================================
# ERROR HANDLING
# =============================================================================

class ContextLayerError(Exception):
    """Base exception for Context Layer API errors"""
    pass


class AuthenticationError(ContextLayerError):
    """Invalid API key"""
    pass


class RateLimitError(ContextLayerError):
    """Rate limit exceeded"""
    pass


class EnhancedContextLayerClient(ContextLayerClient):
    """Client with enhanced error handling"""

    def get_meetings(self, limit: int = 10) -> List[Meeting]:
        try:
            return super().get_meetings(limit)
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                raise AuthenticationError('Invalid API key')
            elif e.response.status_code == 429:
                raise RateLimitError('Rate limit exceeded')
            else:
                raise ContextLayerError(f'API error: {e.response.text}')
        except requests.exceptions.ConnectionError:
            raise ContextLayerError('Network error: Could not connect to API')
        except requests.exceptions.Timeout:
            raise ContextLayerError('Request timeout')


# =============================================================================
# CACHING WRAPPER
# =============================================================================

from functools import lru_cache
from datetime import datetime, timedelta


class CachedContextLayerClient(ContextLayerClient):
    """Client with local caching to reduce API calls"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._cache = {}
        self._cache_duration = timedelta(hours=1)

    def get_meeting_context(self, meeting_id: str, enhance: bool = False) -> MeetingContext:
        cache_key = f"{meeting_id}:{enhance}"

        # Check cache
        if cache_key in self._cache:
            cached_data, cached_time = self._cache[cache_key]
            if datetime.now() - cached_time < self._cache_duration:
                print(f"Using cached context for {meeting_id}")
                return cached_data

        # Fetch from API
        context = super().get_meeting_context(meeting_id, enhance)

        # Store in cache
        self._cache[cache_key] = (context, datetime.now())

        return context


# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    # Run examples
    print("=" * 60)
    print("Context Layer API - Python Examples")
    print("=" * 60)

    # Sync example
    example_usage()

    # Async example
    print("\n\n" + "=" * 60)
    print("Async Example")
    print("=" * 60)
    asyncio.run(async_example_usage())
