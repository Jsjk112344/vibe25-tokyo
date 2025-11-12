// 🚀 JavaScript Integration Examples for Your Friend
// Works with: Vanilla JS, React, Vue, Next.js, Angular, etc.

// ============================================
// 🎯 CORE INTEGRATION (Just 2 Functions!)
// ============================================

const API_BASE = 'https://your-app.vercel.app';  // Your deployed API

// 1. Get available meetings for user selection
async function getMeetings() {
  try {
    const response = await fetch(`${API_BASE}/api/meetings`);
    const data = await response.json();
    return data.meetings;
  } catch (error) {
    console.error('Failed to load meetings:', error);
    return [];
  }
}

// 2. Get context when user clicks a meeting
async function getMeetingContext(meetingId, enhanced = true) {
  try {
    const response = await fetch(`${API_BASE}/api/meeting-context/${meetingId}?enhance=${enhanced}`);
    const data = await response.json();
    return data.context;
  } catch (error) {
    console.error('Failed to load context:', error);
    return null;
  }
}

// ============================================
// 🎨 UI UPDATE FUNCTIONS (Vanilla JS)
// ============================================

// Update the beautiful "Contextual Layer" section
async function updateContextualLayer(meetingId) {
  // Show loading state
  document.querySelector('.contextual-layer').innerHTML = `
    <div class="loading">
      <div class="spinner"></div>
      <p>Loading meeting context...</p>
    </div>
  `;

  try {
    const context = await getMeetingContext(meetingId);
    
    if (!context) {
      throw new Error('No context available');
    }

    // Update the UI with context data
    document.querySelector('.contextual-layer').innerHTML = `
      <div class="context-header">
        <h3>📋 ${context.title}</h3>
        <div class="context-badges">
          <span class="badge industry">${context.translation_hints.industry}</span>
          <span class="badge risk-${context.risk_level}">${context.risk_level} risk</span>
          <span class="badge confidence">${Math.round(context.confidence * 100)}% confidence</span>
        </div>
      </div>

      <div class="context-summary">
        <p>${context.context_summary}</p>
      </div>

      <div class="key-terms">
        <h4>🔑 Key Terms:</h4>
        <div class="terms-list">
          ${context.key_terms.map(term => 
            `<span class="term-chip">${term}</span>`
          ).join('')}
        </div>
      </div>

      <div class="translation-warnings">
        <h4>⚠️ Translation Warnings:</h4>
        ${Object.entries(context.translation_hints.ambiguous_terms).map(([term, explanation]) => `
          <div class="warning-item">
            <strong>"${term}"</strong> → ${explanation}
          </div>
        `).join('')}
      </div>

      <div class="context-stats">
        <div class="stat">👥 ${context.attendee_count} attendees</div>
        <div class="stat">📄 ${context.document_count || 0} documents</div>
        <div class="stat">📧 ${context.email_insights}</div>
      </div>
    `;

  } catch (error) {
    document.querySelector('.contextual-layer').innerHTML = `
      <div class="error-state">
        <p>⚠️ Context unavailable</p>
        <button onclick="updateContextualLayer('${meetingId}')">Retry</button>
      </div>
    `;
  }
}

// ============================================
// 🎭 REACT COMPONENT EXAMPLE
// ============================================

// If your friend uses React, here's a complete component:
const ContextualLayer = () => {
  const [meetings, setMeetings] = useState([]);
  const [selectedContext, setSelectedContext] = useState(null);
  const [loading, setLoading] = useState(false);

  // Load meetings on component mount
  useEffect(() => {
    getMeetings().then(setMeetings);
  }, []);

  const handleMeetingClick = async (meetingId) => {
    setLoading(true);
    const context = await getMeetingContext(meetingId);
    setSelectedContext(context);
    setLoading(false);
  };

  return (
    <div className="contextual-layer">
      <div className="meeting-agenda-context">
        {loading ? (
          <div className="loading">Loading context...</div>
        ) : selectedContext ? (
          <div className="context-display">
            <h3>{selectedContext.title}</h3>
            <p className="summary">{selectedContext.context_summary}</p>
            
            <div className="key-terms">
              {selectedContext.key_terms.map(term => (
                <span key={term} className="term-badge">{term}</span>
              ))}
            </div>

            <div className="warnings">
              {Object.entries(selectedContext.translation_hints.ambiguous_terms).map(([term, explanation]) => (
                <div key={term} className="warning">
                  <strong>"{term}"</strong> → {explanation}
                </div>
              ))}
            </div>
          </div>
        ) : (
          <p>Click on a calendar icon to load context</p>
        )}
      </div>

      {/* Meeting selection icons */}
      <div className="calendar-icons">
        {meetings.map(meeting => (
          <div 
            key={meeting.id}
            className="calendar-icon"
            onClick={() => handleMeetingClick(meeting.id)}
          >
            📅 {meeting.title}
          </div>
        ))}
      </div>
    </div>
  );
};

// ============================================
// 🎪 VUE.JS COMPONENT EXAMPLE  
// ============================================

const ContextualLayerVue = {
  data() {
    return {
      meetings: [],
      selectedContext: null,
      loading: false
    }
  },
  
  async mounted() {
    this.meetings = await getMeetings();
  },
  
  methods: {
    async selectMeeting(meetingId) {
      this.loading = true;
      this.selectedContext = await getMeetingContext(meetingId);
      this.loading = false;
    }
  },
  
  template: `
    <div class="contextual-layer">
      <div v-if="loading" class="loading">Loading context...</div>
      <div v-else-if="selectedContext" class="context-display">
        <h3>{{ selectedContext.title }}</h3>
        <p>{{ selectedContext.context_summary }}</p>
        <div class="key-terms">
          <span v-for="term in selectedContext.key_terms" :key="term" class="term-badge">
            {{ term }}
          </span>
        </div>
      </div>
      
      <div class="calendar-icons">
        <div v-for="meeting in meetings" :key="meeting.id" 
             @click="selectMeeting(meeting.id)" class="calendar-icon">
          📅 {{ meeting.title }}
        </div>
      </div>
    </div>
  `
};

// ============================================
// 🎨 CSS STYLING SUGGESTIONS
// ============================================

const suggestedCSS = `
.contextual-layer {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  padding: 20px;
  color: white;
}

.context-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.context-badges {
  display: flex;
  gap: 8px;
}

.badge {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: bold;
}

.badge.industry { background: rgba(255,255,255,0.2); }
.badge.risk-low { background: #4CAF50; }
.badge.risk-medium { background: #FF9800; }
.badge.risk-high { background: #F44336; }

.key-terms {
  margin: 15px 0;
}

.terms-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.term-chip {
  background: rgba(255,255,255,0.15);
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 14px;
}

.translation-warnings {
  margin: 15px 0;
  padding: 15px;
  background: rgba(255,193,7,0.1);
  border-left: 4px solid #FFC107;
  border-radius: 4px;
}

.warning-item {
  margin: 8px 0;
  font-size: 14px;
}

.calendar-icon {
  cursor: pointer;
  padding: 10px;
  margin: 5px;
  background: rgba(255,255,255,0.1);
  border-radius: 8px;
  transition: all 0.3s ease;
}

.calendar-icon:hover {
  background: rgba(255,255,255,0.2);
  transform: translateY(-2px);
}

.loading {
  text-align: center;
  padding: 40px;
}

.spinner {
  border: 3px solid rgba(255,255,255,0.3);
  border-top: 3px solid white;
  border-radius: 50%;
  width: 30px;
  height: 30px;
  animation: spin 1s linear infinite;
  margin: 0 auto 10px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}
`;

// ============================================
// 🚀 DEPLOYMENT TEST
// ============================================

// Test function your friend can use
async function testIntegration() {
  console.log('🧪 Testing Context Layer Integration...');
  
  try {
    // Test 1: Get meetings
    const meetings = await getMeetings();
    console.log(`✅ Found ${meetings.length} meetings:`, meetings);
    
    // Test 2: Get context for first meeting
    if (meetings.length > 0) {
      const context = await getMeetingContext(meetings[0].id);
      console.log('✅ Context loaded:', {
        title: context.title,
        keyTerms: context.key_terms.length,
        warnings: Object.keys(context.translation_hints.ambiguous_terms).length
      });
    }
    
    console.log('🎉 Integration working perfectly!');
    
  } catch (error) {
    console.error('❌ Integration test failed:', error);
  }
}

// Your friend can run this to test: testIntegration();

export { getMeetings, getMeetingContext, updateContextualLayer, testIntegration };