# 🚀 Context Layer API - Frontend Integration Guide

## 📍 API Endpoints (Production Ready)

### Base URL: `https://your-app.vercel.app`

---

## 🔌 **Frontend Integration Examples**

### 1. **Get Available Meetings**

```javascript
// Fetch meetings for user selection
const getMeetings = async () => {
  const response = await fetch("/api/meetings");
  const data = await response.json();

  return data.meetings; // Array of meeting objects
};

// Example response:
// [
//   {
//     "id": "demo_sms_meeting",
//     "title": "Q4 SMS feature launch",
//     "date_time": "11/13 02:00 PM",
//     "attendee_count": 3,
//     "risk_level": "medium",
//     "preview": "SMS text message notifications with translation concerns"
//   }
// ]
```

### 2. **Get Meeting Context** (Core Feature)

```javascript
// When user clicks on a meeting icon
const getContext = async (meetingId, enhanced = true) => {
  const url = `/api/meeting-context/${meetingId}?enhance=${enhanced}`;
  const response = await fetch(url);
  const data = await response.json();

  return data.context;
};

// Example usage:
const context = await getContext("demo_sms_meeting", true);
console.log(context.translation_hints.ambiguous_terms);
// Output: { "text": "refers to SMS/text messages, not generic text content" }
```

### 3. **Update Your UI** (Integration with the beautiful interface)

```javascript
// Update the "Contextual Layer" section
const updateContextualLayer = async (meetingId) => {
  try {
    const context = await getContext(meetingId);

    // Update the context display
    document.querySelector(".meeting-agenda-context").innerHTML =
      context.context_summary;

    // Show key terms
    const keyTermsHtml = context.key_terms
      .map((term) => `<span class="key-term">${term}</span>`)
      .join("");
    document.querySelector(".key-terms").innerHTML = keyTermsHtml;

    // Show ambiguous terms warnings
    const ambiguousTerms = context.translation_hints.ambiguous_terms;
    const warningsHtml = Object.entries(ambiguousTerms)
      .map(
        ([term, explanation]) =>
          `<div class="warning">⚠️ "${term}" → ${explanation}</div>`
      )
      .join("");
    document.querySelector(".translation-warnings").innerHTML = warningsHtml;

    // Update risk indicator
    document.querySelector(".risk-level").textContent = context.risk_level;
    document.querySelector(".confidence").textContent = `${
      context.confidence * 100
    }%`;
  } catch (error) {
    console.error("Failed to load context:", error);
  }
};
```

### 4. **Translation Preview** (Bonus Feature)

```javascript
// Show how context improves translation
const previewTranslation = async (text, meetingId) => {
  const response = await fetch("/api/translation-preview", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, meeting_id: meetingId }),
  });

  const data = await response.json();
  return data.preview;
};

// Example:
const preview = await previewTranslation(
  "Send me the text",
  "demo_sms_meeting"
);
// Shows context prevents "text" → "sexo" mistranslation
```

---

## 🎨 **UI Integration Examples**

### React Component Example:

```jsx
import { useState, useEffect } from "react";

const ContextualLayer = () => {
  const [meetings, setMeetings] = useState([]);
  const [selectedContext, setSelectedContext] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // Load meetings on component mount
    fetch("/api/meetings")
      .then((res) => res.json())
      .then((data) => setMeetings(data.meetings));
  }, []);

  const handleMeetingSelect = async (meetingId) => {
    setLoading(true);
    try {
      const response = await fetch(
        `/api/meeting-context/${meetingId}?enhance=true`
      );
      const data = await response.json();
      setSelectedContext(data.context);
    } catch (error) {
      console.error("Context loading failed:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="contextual-layer">
      <h2>Meeting Agenda Context</h2>

      {/* Meeting Selection */}
      <div className="meeting-selector">
        {meetings.map((meeting) => (
          <div
            key={meeting.id}
            className="meeting-card"
            onClick={() => handleMeetingSelect(meeting.id)}
          >
            <h3>{meeting.title}</h3>
            <span className={`risk-badge ${meeting.risk_level}`}>
              {meeting.risk_level} risk
            </span>
          </div>
        ))}
      </div>

      {/* Context Display */}
      {selectedContext && (
        <div className="context-display">
          <h3>{selectedContext.title}</h3>
          <p>
            <strong>Industry:</strong>{" "}
            {selectedContext.translation_hints.industry}
          </p>
          <p>
            <strong>Formality:</strong>{" "}
            {selectedContext.translation_hints.formality}
          </p>

          <div className="key-terms">
            <h4>Key Terms:</h4>
            {selectedContext.key_terms.map((term) => (
              <span key={term} className="term-badge">
                {term}
              </span>
            ))}
          </div>

          <div className="ambiguous-terms">
            <h4>Translation Warnings:</h4>
            {Object.entries(
              selectedContext.translation_hints.ambiguous_terms
            ).map(([term, explanation]) => (
              <div key={term} className="warning-item">
                <strong>"{term}"</strong> → {explanation}
              </div>
            ))}
          </div>
        </div>
      )}

      {loading && <div className="loading">Loading context...</div>}
    </div>
  );
};
```

---

## 🚀 **Deployment Instructions**

### 1. Deploy to Vercel:

```bash
# In the context-layer directory
npm i -g vercel
vercel --prod
```

### 2. Add Environment Variable:

```bash
vercel env add DEDALUS_API_KEY
# Paste: dsk_live_bd6da04809ee_0900cdc7991c037e9b58db080d2fcecf
```

### 3. Test Endpoints:

```bash
curl https://your-app.vercel.app/api/health
curl https://your-app.vercel.app/api/meetings
curl https://your-app.vercel.app/api/meeting-context/demo_sms_meeting
```

---

## 🎯 **Integration Benefits**

✅ **Prevents Translation Errors**: Context prevents "text" → "sexo" mistakes  
✅ **Industry-Aware**: Understands technical vs casual language  
✅ **Real AI Analysis**: Powered by your Dedalus Labs integration  
✅ **Easy Integration**: Just 2-3 API calls to transform your app  
✅ **Production Ready**: Error handling, CORS, optimized queries

---

## 📞 **Support**

Your context layer API includes:

- ✅ Meeting context analysis
- ✅ AI-enhanced insights
- ✅ Translation preview
- ✅ Real-time health monitoring

**Your friend just needs to make HTTP requests to get AI-powered context!** 🚀
