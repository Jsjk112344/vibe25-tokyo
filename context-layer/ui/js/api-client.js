// api-client.js - API client for Context Layer API

class ContextLayerAPIClient {
    constructor(baseURL = 'http://localhost:5000') {
        this.baseURL = baseURL;
        this.userToken = localStorage.getItem('userToken') || '';
        this.apiKey = localStorage.getItem('apiKey') || '';
        this.adminSecret = localStorage.getItem('adminSecret') || '';
    }

    /**
     * Set base URL
     */
    setBaseURL(url) {
        this.baseURL = url.replace(/\/$/, ''); // Remove trailing slash
        localStorage.setItem('baseURL', this.baseURL);
    }

    /**
     * Set user token
     */
    setUserToken(token) {
        this.userToken = token;
        localStorage.setItem('userToken', token);
    }

    /**
     * Set API key
     */
    setApiKey(key) {
        this.apiKey = key;
        localStorage.setItem('apiKey', key);
    }

    /**
     * Set admin secret
     */
    setAdminSecret(secret) {
        this.adminSecret = secret;
        localStorage.setItem('adminSecret', secret);
    }

    /**
     * Generic HTTP request handler
     */
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;

        const defaultHeaders = {
            'Content-Type': 'application/json'
        };

        const config = {
            method: options.method || 'GET',
            headers: { ...defaultHeaders, ...options.headers }
        };

        if (options.body) {
            config.body = JSON.stringify(options.body);
        }

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok) {
                throw {
                    status: response.status,
                    message: data.error || 'Request failed',
                    data: data
                };
            }

            return {
                success: true,
                status: response.status,
                data: data
            };

        } catch (error) {
            if (error.status) {
                // HTTP error
                return {
                    success: false,
                    status: error.status,
                    error: error.message,
                    data: error.data
                };
            } else {
                // Network error
                return {
                    success: false,
                    error: `Network error: ${error.message}`,
                    data: null
                };
            }
        }
    }

    // =========================================================================
    // AUTHENTICATION ENDPOINTS
    // =========================================================================

    /**
     * GET /api/auth/google - Initiate OAuth flow
     */
    async startOAuthFlow() {
        return await this.request('/api/auth/google');
    }

    /**
     * GET /api/auth/status - Check auth status
     */
    async checkAuthStatus() {
        return await this.request('/api/auth/status', {
            headers: {
                'Authorization': `Bearer ${this.userToken}`
            }
        });
    }

    // =========================================================================
    // USER ENDPOINTS (OAuth Token Required)
    // =========================================================================

    /**
     * GET /api/user/meetings - Get user's meetings
     */
    async getUserMeetings(limit = 10) {
        return await this.request(`/api/user/meetings?limit=${limit}`, {
            headers: {
                'Authorization': `Bearer ${this.userToken}`
            }
        });
    }

    /**
     * GET /api/user/meeting-context/:id - Get meeting context
     */
    async getUserMeetingContext(meetingId, enhance = false) {
        const enhanceParam = enhance ? '?enhance=true' : '';
        return await this.request(`/api/user/meeting-context/${meetingId}${enhanceParam}`, {
            headers: {
                'Authorization': `Bearer ${this.userToken}`
            }
        });
    }

    // =========================================================================
    // DEVELOPER ENDPOINTS (OAuth Token Required)
    // =========================================================================

    /**
     * POST /api/developer/request-key - Request API key
     */
    async requestAPIKey(developerEmail, appName, appDescription) {
        return await this.request('/api/developer/request-key', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${this.userToken}`
            },
            body: {
                developer_email: developerEmail,
                app_name: appName,
                app_description: appDescription
            }
        });
    }

    /**
     * GET /api/developer/my-keys - Get user's API keys
     */
    async getMyAPIKeys() {
        return await this.request('/api/developer/my-keys', {
            headers: {
                'Authorization': `Bearer ${this.userToken}`
            }
        });
    }

    // =========================================================================
    // DEVELOPER API ENDPOINTS (API Key Required)
    // =========================================================================

    /**
     * GET /api/meetings - Get meetings (via API key)
     */
    async getMeetingsWithAPIKey(limit = 10) {
        return await this.request(`/api/meetings?limit=${limit}`, {
            headers: {
                'Authorization': `Bearer ${this.apiKey}`
            }
        });
    }

    /**
     * GET /api/meeting-context/:id - Get context (via API key)
     */
    async getMeetingContextWithAPIKey(meetingId, enhance = false) {
        const enhanceParam = enhance ? '?enhance=true' : '';
        return await this.request(`/api/meeting-context/${meetingId}${enhanceParam}`, {
            headers: {
                'Authorization': `Bearer ${this.apiKey}`
            }
        });
    }

    // =========================================================================
    // ADMIN ENDPOINTS (Admin Secret Required)
    // =========================================================================

    /**
     * GET /api/admin/pending-keys - Get pending API key requests
     */
    async getPendingKeys() {
        return await this.request('/api/admin/pending-keys', {
            headers: {
                'X-Admin-Secret': this.adminSecret
            }
        });
    }

    /**
     * POST /api/admin/approve-key/:id - Approve API key
     */
    async approveAPIKey(keyId) {
        return await this.request(`/api/admin/approve-key/${keyId}`, {
            method: 'POST',
            headers: {
                'X-Admin-Secret': this.adminSecret
            }
        });
    }

    // =========================================================================
    // UTILITY ENDPOINTS
    // =========================================================================

    /**
     * GET /api/health - Health check
     */
    async healthCheck() {
        return await this.request('/api/health');
    }

    /**
     * GET /api/docs - Get API documentation
     */
    async getAPIDocs() {
        return await this.request('/api/docs');
    }
}

// Export for use in other files
window.ContextLayerAPIClient = ContextLayerAPIClient;
