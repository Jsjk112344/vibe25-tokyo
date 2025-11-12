# Frontend Integration Guide

## 🎯 How to Integrate Context Layer with Speech-to-Text UI

### API Endpoints for Your Frontend

Your context extraction system is now ready to integrate with the Speech-to-Text UI! Here are the endpoints:

#### 1. **GET /api/meetings** - List Available Meetings

Returns meetings for user selection in the UI

```javascript
// Fetch meetings for dropdown/selector
fetch("http://localhost:5001/api/meetings")
  .then((response) => response.json())
  .then((data) => {
    if (data.success) {
      // Populate meeting selector with data.meetings
      console.log(`Found ${data.count} meetings`);
      data.meetings.forEach((meeting) => {
        console.log(`${meeting.title} - ${meeting.date_time}`);
      });
    }
  });
```

#### 2. **GET /api/context/{meeting_id}** - Get Full Context

Returns complete context when user clicks on a meeting

```javascript
// When user clicks on meeting in UI
async function loadMeetingContext(meetingId) {
  const response = await fetch(
    `http://localhost:5001/api/context/${meetingId}`
  );
  const context = await response.json();

  if (context.success) {
    // Update the "Contextual Layer" section in your UI
    updateContextualLayer(context);
  }
}

function updateContextualLayer(context) {
  // Update the green "Contextual Layer" panel
  const contextPanel = document.querySelector(".contextual-layer");

  // Show meeting context
  contextPanel.innerHTML = `
    <h3>Meeting Context: ${context.meeting.title}</h3>
    <p><strong>Industry:</strong> ${
      context.translation_insights.industry_context
    }</p>
    <p><strong>Formality:</strong> ${
      context.translation_insights.formality_level
    }</p>
    
    <h4>Key Translation Insights:</h4>
    <ul>
      ${Object.entries(context.translation_insights.ambiguous_terms)
        .map(
          ([term, meaning]) =>
            `<li><strong>"${term}"</strong> → ${meaning}</li>`
        )
        .join("")}
    </ul>
    
    <h4>Sources:</h4>
    <p>📧 ${context.sources.emails.count} related emails analyzed</p>
    <p>📄 ${context.sources.documents.count} documents processed</p>
  `;
}
```

#### 3. **GET /api/demo-context** - Demo Data

Perfect for testing without Google API setup

### 🔧 Frontend Integration Steps

#### Step 1: Add Meeting Selector

Add a dropdown or button grid where the current "This is tech demo" text is:

```html
<div class="contextual-layer">
  <h3>Meeting Agenda Context:</h3>
  <select id="meeting-selector" onchange="loadMeetingContext(this.value)">
    <option value="">Select a meeting...</option>
    <!-- Populated by /api/meetings -->
  </select>

  <div id="context-display">
    <!-- Context info appears here -->
  </div>
</div>
```

#### Step 2: Load Meetings on Page Load

```javascript
window.onload = async function () {
  try {
    const response = await fetch("http://localhost:5001/api/meetings");
    const data = await response.json();

    const selector = document.getElementById("meeting-selector");
    data.meetings.forEach((meeting) => {
      const option = document.createElement("option");
      option.value = meeting.id;
      option.textContent = `${meeting.title} - ${meeting.date_time}`;
      selector.appendChild(option);
    });
  } catch (error) {
    // Fallback to demo data
    loadDemoContext();
  }
};

async function loadDemoContext() {
  const response = await fetch("http://localhost:5001/api/demo-context");
  const context = await response.json();
  updateContextualLayer(context);
}
```

#### Step 3: Use Context in Speech Processing

When processing speech-to-text, use the context insights:

```javascript
function processSpeechWithContext(transcribedText, context) {
  // Apply translation hints
  const insights = context.translation_insights;

  // Example: If transcribed text contains ambiguous terms
  let processedText = transcribedText;

  Object.entries(insights.ambiguous_terms).forEach(([term, clarification]) => {
    if (processedText.toLowerCase().includes(term.toLowerCase())) {
      // Apply context-aware processing
      console.log(`Applying context: "${term}" means ${clarification}`);
      // Add your translation logic here
    }
  });

  return {
    original: transcribedText,
    processed: processedText,
    context_applied: insights,
  };
}
```

### 🚀 Quick Test

1. **Start the API:**

```bash
python frontend_api.py
```

2. **Test endpoints:**

```bash
# Test demo context
curl http://localhost:5001/api/demo-context

# Test meetings list (requires Google API)
curl http://localhost:5001/api/meetings

# Test health
curl http://localhost:5001/api/health
```

3. **Integration in your frontend:**
   - Replace "This is tech demo" with meeting selector
   - Call API when user selects meeting
   - Update contextual layer with translation insights
   - Use insights in speech-to-text processing

### 🎯 Expected User Flow

1. **User opens Speech-to-Text app**
2. **Contextual Layer shows meeting selector** (from `/api/meetings`)
3. **User clicks on "Q4 SMS Feature Launch"**
4. **Frontend calls** `/api/context/1vnt678duh...`
5. **Context panel updates** with translation insights:
   - "text" → means SMS/text message
   - Industry: software/mobile
   - Formality: professional
6. **User starts speaking** ("Send me the text about the beta rollout")
7. **Speech processing uses context** to correctly interpret "text" as "text message"
8. **Translation is more accurate** because of meeting context

This integration will make your Speech-to-Text system context-aware and dramatically improve translation accuracy!
