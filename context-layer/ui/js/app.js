// app.js - Main application logic for Context Layer API Test Dashboard

// Initialize API client
let apiClient;

// DOM Ready
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    loadSavedCredentials();
});

/**
 * Initialize application
 */
function initializeApp() {
    const savedBaseURL = localStorage.getItem('baseURL') || 'http://localhost:5000';
    apiClient = new ContextLayerAPIClient(savedBaseURL);

    document.getElementById('apiBaseUrl').value = savedBaseURL;

    updateAuthStatus();
}

/**
 * Setup all event listeners
 */
function setupEventListeners() {
    // Tab navigation
    document.querySelectorAll('.tab-button').forEach(button => {
        button.addEventListener('click', () => switchTab(button.dataset.tab));
    });

    // Authentication tab
    document.getElementById('btnStartOAuth').addEventListener('click', startOAuthFlow);
    document.getElementById('btnCheckAuthStatus').addEventListener('click', checkAuthStatus);
    document.getElementById('btnSaveToken').addEventListener('click', saveUserToken);
    document.getElementById('btnSaveApiKey').addEventListener('click', saveAPIKey);

    // User endpoints tab
    document.getElementById('btnGetUserMeetings').addEventListener('click', getUserMeetings);
    document.getElementById('btnGetMeetingContext').addEventListener('click', getMeetingContext);

    // Developer API tab
    document.getElementById('btnRequestApiKey').addEventListener('click', requestAPIKey);
    document.getElementById('btnGetMyKeys').addEventListener('click', getMyAPIKeys);
    document.getElementById('btnGetApiMeetings').addEventListener('click', getAPIKeyMeetings);

    // Admin panel tab
    document.getElementById('btnSaveAdminSecret').addEventListener('click', saveAdminSecret);
    document.getElementById('btnGetPendingKeys').addEventListener('click', getPendingKeys);
    document.getElementById('btnApproveKey').addEventListener('click', approveKey);

    // Docs tab
    document.getElementById('btnGetApiDocs').addEventListener('click', getAPIDocs);
    document.getElementById('btnHealthCheck').addEventListener('click', healthCheck);

    // API Base URL change
    document.getElementById('apiBaseUrl').addEventListener('change', (e) => {
        apiClient.setBaseURL(e.target.value);
        showToast('Base URL updated', 'success');
    });
}

/**
 * Load saved credentials from localStorage
 */
function loadSavedCredentials() {
    const userToken = localStorage.getItem('userToken');
    const apiKey = localStorage.getItem('apiKey');
    const adminSecret = localStorage.getItem('adminSecret');

    if (userToken) document.getElementById('userToken').value = userToken;
    if (apiKey) document.getElementById('apiKey').value = apiKey;
    if (adminSecret) document.getElementById('adminSecret').value = adminSecret;
}

/**
 * Switch between tabs
 */
function switchTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });

    // Remove active from all buttons
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });

    // Show selected tab
    document.getElementById(tabName).classList.add('active');

    // Activate button
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
}

// =============================================================================
// AUTHENTICATION FUNCTIONS
// =============================================================================

async function startOAuthFlow() {
    showLoading('oauthInstructions');

    const result = await apiClient.startOAuthFlow();

    if (result.success && result.data.authorization_url) {
        document.getElementById('oauthInstructions').style.display = 'block';
        document.getElementById('oauthUrl').innerHTML = `
            <p><strong>OAuth URL:</strong></p>
            <a href="${result.data.authorization_url}" target="_blank" class="btn btn-primary">
                Click to Authorize with Google
            </a>
            <p class="mt-2"><small>After authorization, copy your token from the callback response.</small></p>
        `;
        displayResult('authResult', result, 'OAuth URL generated successfully');
    } else {
        displayResult('authResult', result, 'Failed to generate OAuth URL');
    }
}

async function checkAuthStatus() {
    showLoading('authResult');

    const result = await apiClient.checkAuthStatus();

    if (result.success) {
        displayResult('authResult', result, 'Authentication valid!');
        updateAuthStatus(true, result.data.user);
    } else {
        displayResult('authResult', result, 'Authentication failed');
        updateAuthStatus(false);
    }
}

function saveUserToken() {
    const token = document.getElementById('userToken').value.trim();

    if (!token) {
        showToast('Please enter a user token', 'error');
        return;
    }

    apiClient.setUserToken(token);
    showToast('User token saved!', 'success');
    updateAuthStatus();
}

function saveAPIKey() {
    const key = document.getElementById('apiKey').value.trim();

    if (!key) {
        showToast('Please enter an API key', 'error');
        return;
    }

    apiClient.setApiKey(key);
    showToast('API key saved!', 'success');
}

function saveAdminSecret() {
    const secret = document.getElementById('adminSecret').value.trim();

    if (!secret) {
        showToast('Please enter admin secret', 'error');
        return;
    }

    apiClient.setAdminSecret(secret);
    showToast('Admin secret saved!', 'success');
}

function updateAuthStatus(isAuthenticated = null, user = null) {
    const statusIndicator = document.getElementById('statusIndicator');
    const authText = document.getElementById('authText');

    if (isAuthenticated === null) {
        // Check if token exists
        isAuthenticated = !!apiClient.userToken;
    }

    if (isAuthenticated) {
        statusIndicator.className = 'status-indicator status-online';
        authText.textContent = user ? `Authenticated as ${user.email}` : 'Authenticated';
    } else {
        statusIndicator.className = 'status-indicator status-offline';
        authText.textContent = 'Not Authenticated';
    }
}

// =============================================================================
// USER ENDPOINT FUNCTIONS
// =============================================================================

async function getUserMeetings() {
    const limit = parseInt(document.getElementById('meetingsLimit').value);

    showLoading('userMeetingsResult');
    showLoading('meetingsList');

    const result = await apiClient.getUserMeetings(limit);

    if (result.success && result.data.meetings) {
        displayResult('userMeetingsResult', result, `Found ${result.data.meetings.length} meetings`);
        displayMeetingsList(result.data.meetings, 'meetingsList');
    } else {
        displayResult('userMeetingsResult', result, 'Failed to fetch meetings');
        document.getElementById('meetingsList').innerHTML = '';
    }
}

async function getMeetingContext() {
    const meetingId = document.getElementById('meetingId').value.trim();
    const enhance = document.getElementById('enhanceContext').checked;

    if (!meetingId) {
        showToast('Please enter a meeting ID', 'error');
        return;
    }

    showLoading('meetingContextResult');
    showLoading('contextDisplay');

    const result = await apiClient.getUserMeetingContext(meetingId, enhance);

    if (result.success && result.data.context) {
        displayResult('meetingContextResult', result, 'Context retrieved successfully');
        displayMeetingContext(result.data.context, 'contextDisplay');
    } else {
        displayResult('meetingContextResult', result, 'Failed to fetch context');
        document.getElementById('contextDisplay').innerHTML = '';
    }
}

// =============================================================================
// DEVELOPER ENDPOINT FUNCTIONS
// =============================================================================

async function requestAPIKey() {
    const email = document.getElementById('devEmail').value.trim();
    const appName = document.getElementById('appName').value.trim();
    const appDesc = document.getElementById('appDescription').value.trim();

    if (!email || !appName) {
        showToast('Email and app name are required', 'error');
        return;
    }

    showLoading('apiKeyRequestResult');

    const result = await apiClient.requestAPIKey(email, appName, appDesc);

    if (result.success && result.data.api_key) {
        const apiKeyData = result.data.api_key;
        displayResult('apiKeyRequestResult', result, 'API key requested successfully!');

        // Show the API key prominently
        document.getElementById('apiKeyRequestResult').innerHTML += `
            <div class="alert alert-warning mt-3">
                <h4>⚠️ Save Your API Key</h4>
                <p>This is your API key. Save it now - it won't be shown again!</p>
                <div class="code-block">${apiKeyData.api_key || apiKeyData.api_key_prefix}</div>
                <p><small>Status: ${apiKeyData.approved_by_admin ? 'Approved' : 'Pending Approval'}</small></p>
            </div>
        `;
    } else {
        displayResult('apiKeyRequestResult', result, 'Failed to request API key');
    }
}

async function getMyAPIKeys() {
    showLoading('myKeysResult');
    showLoading('keysList');

    const result = await apiClient.getMyAPIKeys();

    if (result.success && result.data.api_keys) {
        displayResult('myKeysResult', result, `Found ${result.data.api_keys.length} API keys`);
        displayAPIKeysList(result.data.api_keys, 'keysList');
    } else {
        displayResult('myKeysResult', result, 'Failed to fetch API keys');
        document.getElementById('keysList').innerHTML = '';
    }
}

async function getAPIKeyMeetings() {
    const limit = parseInt(document.getElementById('apiMeetingsLimit').value);

    showLoading('apiMeetingsResult');

    const result = await apiClient.getMeetingsWithAPIKey(limit);

    if (result.success && result.data.meetings) {
        displayResult('apiMeetingsResult', result, `Found ${result.data.meetings.length} meetings (via API key)`);
    } else {
        displayResult('apiMeetingsResult', result, 'Failed to fetch meetings with API key');
    }
}

// =============================================================================
// ADMIN PANEL FUNCTIONS
// =============================================================================

async function getPendingKeys() {
    showLoading('pendingKeysResult');
    showLoading('pendingKeysList');

    const result = await apiClient.getPendingKeys();

    if (result.success && result.data.pending_keys) {
        displayResult('pendingKeysResult', result, `Found ${result.data.pending_keys.length} pending keys`);
        displayPendingKeysList(result.data.pending_keys, 'pendingKeysList');
    } else {
        displayResult('pendingKeysResult', result, 'Failed to fetch pending keys');
        document.getElementById('pendingKeysList').innerHTML = '';
    }
}

async function approveKey() {
    const keyId = document.getElementById('keyIdToApprove').value.trim();

    if (!keyId) {
        showToast('Please enter a key ID', 'error');
        return;
    }

    showLoading('approveKeyResult');

    const result = await apiClient.approveAPIKey(keyId);

    if (result.success) {
        displayResult('approveKeyResult', result, 'API key approved successfully!');
        showToast('Key approved!', 'success');

        // Clear the input
        document.getElementById('keyIdToApprove').value = '';

        // Refresh pending keys list
        getPendingKeys();
    } else {
        displayResult('approveKeyResult', result, 'Failed to approve API key');
    }
}

// =============================================================================
// UTILITY FUNCTIONS
// =============================================================================

async function healthCheck() {
    showLoading('healthCheckResult');

    const result = await apiClient.healthCheck();

    if (result.success) {
        displayResult('healthCheckResult', result, 'API is healthy!');
    } else {
        displayResult('healthCheckResult', result, 'Health check failed');
    }
}

async function getAPIDocs() {
    showLoading('apiDocsResult');
    showLoading('apiDocsDisplay');

    const result = await apiClient.getAPIDocs();

    if (result.success) {
        displayResult('apiDocsResult', result, 'API docs loaded');
        displayAPIDocs(result.data, 'apiDocsDisplay');
    } else {
        displayResult('apiDocsResult', result, 'Failed to load API docs');
        document.getElementById('apiDocsDisplay').innerHTML = '';
    }
}

// =============================================================================
// DISPLAY HELPER FUNCTIONS
// =============================================================================

function displayResult(elementId, result, message) {
    const element = document.getElementById(elementId);

    const statusClass = result.success ? 'success' : 'error';
    const statusIcon = result.success ? '✅' : '❌';

    element.innerHTML = `
        <div class="alert alert-${statusClass}">
            <p><strong>${statusIcon} ${message}</strong></p>
            <p><small>Status: ${result.status || 'N/A'}</small></p>
        </div>
        <details class="json-details">
            <summary>View Raw Response</summary>
            <pre class="json-block">${JSON.stringify(result.data || result, null, 2)}</pre>
        </details>
    `;
}

function displayMeetingsList(meetings, elementId) {
    const element = document.getElementById(elementId);

    if (meetings.length === 0) {
        element.innerHTML = '<p class="text-muted">No meetings found.</p>';
        return;
    }

    const meetingsHTML = meetings.map(meeting => `
        <div class="meeting-card" onclick="selectMeeting('${meeting.id}', '${escapeHtml(meeting.title)}')">
            <h4>${escapeHtml(meeting.title)}</h4>
            <p class="text-muted">${meeting.date_time || 'No date'}</p>
            <div class="meeting-meta">
                <span class="badge">👥 ${meeting.attendee_count} attendees</span>
                <span class="badge badge-${meeting.risk_level}">${meeting.risk_level || 'unknown'} risk</span>
            </div>
            <p class="meeting-preview">${escapeHtml(meeting.preview || '')}</p>
            <button class="btn btn-sm btn-primary" onclick="event.stopPropagation(); selectMeetingForContext('${meeting.id}')">
                Get Context
            </button>
        </div>
    `).join('');

    element.innerHTML = meetingsHTML;
}

function selectMeeting(id, title) {
    document.getElementById('meetingId').value = id;
    showToast(`Selected: ${title}`, 'info');
}

function selectMeetingForContext(id) {
    document.getElementById('meetingId').value = id;
    getMeetingContext();
}

function displayMeetingContext(context, elementId) {
    const element = document.getElementById(elementId);

    element.innerHTML = `
        <div class="context-card">
            <h3>📋 ${escapeHtml(context.title)}</h3>
            <p class="text-muted">${context.date_time || ''}</p>

            <div class="context-section">
                <h4>📌 Topics</h4>
                <div class="tags">
                    ${(context.topics || []).map(topic => `<span class="tag">${escapeHtml(topic)}</span>`).join('')}
                </div>
            </div>

            <div class="context-section">
                <h4>🔑 Key Terms</h4>
                <div class="tags">
                    ${(context.key_terms || []).map(term => `<span class="tag tag-primary">${escapeHtml(term)}</span>`).join('')}
                </div>
            </div>

            <div class="context-section">
                <h4>📝 Summary</h4>
                <p>${escapeHtml(context.context_summary || 'No summary available')}</p>
            </div>

            <div class="context-section">
                <h4>🎯 Translation Hints</h4>
                <div class="translation-hints">
                    <p><strong>Industry:</strong> ${escapeHtml(context.translation_hints?.industry || 'N/A')}</p>
                    <p><strong>Formality:</strong> ${escapeHtml(context.translation_hints?.formality || 'N/A')}</p>
                    <p><strong>Cultural Context:</strong> ${escapeHtml(context.translation_hints?.cultural_context || 'N/A')}</p>

                    ${displayAmbiguousTerms(context.translation_hints?.ambiguous_terms)}
                </div>
            </div>

            <div class="context-section">
                <h4>📧 Email Insights</h4>
                <p>${escapeHtml(context.email_insights || 'No email insights')}</p>
            </div>

            <div class="context-stats">
                <span class="badge">👥 ${context.attendee_count || 0} attendees</span>
                <span class="badge">📄 ${context.document_count || 0} documents</span>
                <span class="badge badge-${context.risk_level}">${context.risk_level || 'unknown'} risk</span>
                <span class="badge">📊 ${Math.round((context.confidence || 0) * 100)}% confidence</span>
            </div>
        </div>
    `;
}

function displayAmbiguousTerms(terms) {
    if (!terms || Object.keys(terms).length === 0) {
        return '<p><em>No ambiguous terms identified</em></p>';
    }

    return `
        <div class="ambiguous-terms">
            <p><strong>Ambiguous Terms:</strong></p>
            <ul>
                ${Object.entries(terms).map(([term, meaning]) => `
                    <li><strong>${escapeHtml(term)}:</strong> ${escapeHtml(meaning)}</li>
                `).join('')}
            </ul>
        </div>
    `;
}

function displayAPIKeysList(keys, elementId) {
    const element = document.getElementById(elementId);

    if (keys.length === 0) {
        element.innerHTML = '<p class="text-muted">No API keys found.</p>';
        return;
    }

    const keysHTML = keys.map(key => `
        <div class="api-key-card">
            <h4>${escapeHtml(key.app_name || 'Unnamed App')}</h4>
            <p><strong>Prefix:</strong> <code>${escapeHtml(key.api_key_prefix)}</code></p>
            <p><strong>Developer:</strong> ${escapeHtml(key.developer_email)}</p>
            <div class="key-meta">
                <span class="badge ${key.is_active ? 'badge-success' : 'badge-warning'}">
                    ${key.is_active ? 'Active' : 'Inactive'}
                </span>
                <span class="badge ${key.approved_by_admin ? 'badge-success' : 'badge-warning'}">
                    ${key.approved_by_admin ? 'Approved' : 'Pending'}
                </span>
            </div>
            <p class="text-muted"><small>Requests: ${key.total_requests || 0}</small></p>
            <p class="text-muted"><small>Created: ${key.created_at || 'N/A'}</small></p>
        </div>
    `).join('');

    element.innerHTML = keysHTML;
}

function displayPendingKeysList(keys, elementId) {
    const element = document.getElementById(elementId);

    if (keys.length === 0) {
        element.innerHTML = '<p class="text-muted">No pending keys.</p>';
        return;
    }

    const keysHTML = keys.map(key => `
        <div class="pending-key-card">
            <h4>${escapeHtml(key.app_name || 'Unnamed App')}</h4>
            <p><strong>Developer:</strong> ${escapeHtml(key.developer_email)}</p>
            <p><strong>Description:</strong> ${escapeHtml(key.app_description || 'N/A')}</p>
            <p class="text-muted"><small>Requested: ${key.created_at || 'N/A'}</small></p>
            <button class="btn btn-success btn-sm" onclick="approveKeyById('${key.id}')">
                Approve
            </button>
            <code class="key-id">${key.id}</code>
        </div>
    `).join('');

    element.innerHTML = keysHTML;
}

function approveKeyById(keyId) {
    document.getElementById('keyIdToApprove').value = keyId;
    approveKey();
}

function displayAPIDocs(docs, elementId) {
    const element = document.getElementById(elementId);

    element.innerHTML = `
        <div class="api-docs-content">
            <h3>Version: ${escapeHtml(docs.version || 'N/A')}</h3>

            <div class="docs-section">
                <h4>🔐 Authentication</h4>
                <pre class="json-block">${JSON.stringify(docs.authentication, null, 2)}</pre>
            </div>

            <div class="docs-section">
                <h4>📡 Endpoints</h4>
                <pre class="json-block">${JSON.stringify(docs.endpoints, null, 2)}</pre>
            </div>

            <div class="docs-section">
                <h4>💡 Examples</h4>
                <pre class="json-block">${JSON.stringify(docs.examples, null, 2)}</pre>
            </div>
        </div>
    `;
}

function showLoading(elementId) {
    const element = document.getElementById(elementId);
    element.innerHTML = '<div class="loading">Loading...</div>';
}

function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast toast-${type} show`;

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
