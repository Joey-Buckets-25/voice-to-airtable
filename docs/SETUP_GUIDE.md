# Build Your Own Voice-to-Airtable Automation

## What You'll Build

A voice-powered task management system that:
- Records voice notes from your phone
- Transcribes with OpenAI Whisper
- Uses GPT-4 to categorize and extract structured data
- Automatically adds to the correct Airtable table
- Costs ~$1/month for 100+ voice notes

**Result:** Speak a task, it appears in Airtable in seconds. 10x faster than manual entry.

---

## Prerequisites

**Required accounts (all have free tiers):**
- Google Cloud account (free tier: 2M function calls/month)
- OpenAI account with credits (Whisper: $0.006/min, GPT-4: ~$0.01/1K tokens)
- Airtable account (free tier: 1,000 records)
- Firebase account (free tier: 10GB hosting)

**Required software:**
- Python 3.11+
- Node.js (for Firebase CLI)
- gcloud CLI
- A computer (Windows/Mac/Linux)

**Time required:** 1-2 hours for first-time setup

---

## Architecture Overview

```
Phone → Web Interface (Firebase) → Cloud Function (Google Cloud) → Whisper (transcribe) → GPT-4 (parse) → Airtable API
```

**Cost breakdown (100 voice notes/month):**
- Whisper: $0.30
- GPT-4: $0.50
- Cloud Functions: FREE (under 2M calls)
- Firebase Hosting: FREE (under 10GB)
- **Total: ~$0.80/month**

---

## Part 1: Set Up Airtable (15 minutes)

### 1.1 Create Your Base

1. Go to https://airtable.com
2. Create new base: "Task Management"
3. Create these tables (or customize to your needs):

**Table 1: Tasks**
- Name (Single line text)
- Status (Single select): To Do, In Progress, Done
- Priority (Single select): High, Medium, Low
- Due Date (Date)
- Notes (Long text)

**Table 2: Projects**
- Name (Single line text)
- Status (Single select): Planning, Active, Completed
- Priority (Single select): High, Medium, Low
- Start Date (Date)
- End Date (Date)

**Table 3: Ideas**
- Name (Single line text)
- Category (Single select): Content, Learning, Life, Work
- Notes (Long text)

### 1.2 Get Your API Credentials

1. Go to https://airtable.com/create/tokens
2. Click "Create new token"
3. Name: "Voice Automation"
4. Scopes:
   - `data.records:read`
   - `data.records:write`
   - `schema.bases:read`
5. Add access to your base
6. Click "Create token"
7. **Save this token** (starts with `pat...`)

### 1.3 Get Base ID and Table IDs

1. Open your Airtable base
2. Base ID is in the URL: `airtable.com/appXXXXXXXXXXXXXX/...`
   - The `appXXXXXXXXXXXXXX` is your Base ID
3. For each table, click on it and look at URL: `airtable.com/appXXX/tblYYYYYYYYYYYY/...`
   - The `tblYYYYYYYYYYYY` is the Table ID
4. **Save these IDs** - you'll need them for deployment

---

## Part 2: Set Up OpenAI (5 minutes)

1. Go to https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Name: "Voice to Airtable"
4. **Save this key** (starts with `sk-proj-...`)
5. Ensure billing is enabled at https://platform.openai.com/settings/billing
6. Add at least $5 credit (will last months)

---

## Part 3: Set Up Google Cloud (15 minutes)

### 3.1 Create Project

1. Go to https://console.cloud.google.com
2. Click "Select a project" → "New Project"
3. Name: "voice-to-airtable"
4. Click "Create"

### 3.2 Enable APIs

```bash
gcloud services enable cloudfunctions.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
```

### 3.3 Set Up Billing

1. Go to https://console.cloud.google.com/billing
2. Link a billing account
3. **You'll stay in free tier** - 2M function calls/month free

---

## Part 4: Build the Cloud Function (30 minutes)

### 4.1 Download the Code

Create a folder called `voice-to-airtable` with these files:

**File 1: `requirements.txt`**
```
functions-framework==3.*
openai>=1.50.0
requests==2.31.0
flask==3.0.0
```

**File 2: `main.py`**
```python
"""
Voice to Airtable Automation
Transcribes audio using Whisper, parses with GPT-4, adds to Airtable
"""

import os
import json
import tempfile
from datetime import datetime, timedelta
import re
from openai import OpenAI
import requests
from flask import Request, jsonify
import functions_framework

# Initialize OpenAI client
client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

# Airtable configuration
AIRTABLE_TOKEN = os.environ.get('AIRTABLE_TOKEN')
AIRTABLE_BASE_ID = os.environ.get('AIRTABLE_BASE_ID')

# Table IDs - configure these for your tables
TABLE_IDS = {
    'tasks': os.environ.get('TABLE_ID_TASKS'),
    'projects': os.environ.get('TABLE_ID_PROJECTS'),
    'ideas': os.environ.get('TABLE_ID_IDEAS')
}

AIRTABLE_API_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}"


def transcribe_audio(audio_file_path: str) -> str:
    """Transcribe audio using OpenAI Whisper"""
    try:
        with open(audio_file_path, 'rb') as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language="en"
            )
        return transcript.text
    except Exception as e:
        print(f"Transcription error: {e}")
        raise


def parse_natural_date(date_str: str) -> str:
    """Convert natural language dates to ISO format"""
    date_str = date_str.lower().strip()
    today = datetime.now()
    
    if 'today' in date_str:
        return today.strftime('%Y-%m-%d')
    elif 'tomorrow' in date_str:
        return (today + timedelta(days=1)).strftime('%Y-%m-%d')
    elif 'next week' in date_str:
        return (today + timedelta(days=7)).strftime('%Y-%m-%d')
    
    days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
    for i, day in enumerate(days):
        if f'next {day}' in date_str:
            days_ahead = i - today.weekday()
            if days_ahead <= 0:
                days_ahead += 7
            return (today + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
    
    return (today + timedelta(days=7)).strftime('%Y-%m-%d')


def parse_with_gpt(transcript: str) -> dict:
    """Use GPT-4 to parse transcript and extract structured data"""
    
    system_prompt = """You are an AI assistant that categorizes voice notes into structured task data for Airtable.

Analyze the transcript and extract:

TASKS table (for quick action items):
- Name (task description)
- Status: To Do, In Progress, Done
- Priority: High, Medium, Low
- Due Date
- Notes

PROJECTS table (for larger initiatives):
- Name (project name)
- Status: Planning, Active, Completed
- Priority: High, Medium, Low
- Start Date
- End Date

IDEAS table (for brainstorming):
- Name (idea title)
- Category: Content, Learning, Life, Work
- Notes (details)

Return JSON:
{
    "table": "tasks|projects|ideas",
    "fields": {
        "Name": "...",
        ... other fields ...
    },
    "confidence": "high|medium|low",
    "reasoning": "why this table"
}

Rules:
- Use EXACT field names as shown
- Dates in YYYY-MM-DD format
- Today is """ + datetime.now().strftime('%Y-%m-%d') + """
- Default Status: tasks="To Do", projects="Planning"
- If info missing, use sensible defaults or omit
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Transcript: {transcript}"}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        
        # Post-process dates
        if 'fields' in result:
            for date_field in ['Due Date', 'Start Date', 'End Date']:
                if date_field in result['fields']:
                    date_val = result['fields'][date_field]
                    if isinstance(date_val, str) and not re.match(r'\d{4}-\d{2}-\d{2}', date_val):
                        result['fields'][date_field] = parse_natural_date(date_val)
        
        return result
    
    except Exception as e:
        print(f"GPT parsing error: {e}")
        raise


def add_to_airtable(table_name: str, fields: dict) -> dict:
    """Add record to Airtable"""
    
    table_id = TABLE_IDS.get(table_name)
    if not table_id:
        raise ValueError(f"Unknown table: {table_name}")
    
    url = f"{AIRTABLE_API_URL}/{table_id}"
    
    headers = {
        "Authorization": f"Bearer {AIRTABLE_TOKEN}",
        "Content-Type": "application/json"
    }
    
    data = {
        "fields": fields
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        return response.json()
    
    except requests.exceptions.RequestException as e:
        print(f"Airtable API error: {e}")
        print(f"Response: {response.text if response else 'No response'}")
        raise


@functions_framework.http
def process_voice_note(request: Request):
    """Main Cloud Function entry point"""
    
    # Handle CORS
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'POST',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Max-Age': '3600'
        }
        return ('', 204, headers)
    
    headers = {
        'Access-Control-Allow-Origin': '*'
    }
    
    try:
        # Get audio file
        if 'audio' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No audio file provided'
            }), 400, headers
        
        audio_file = request.files['audio']
        
        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.webm') as temp_audio:
            audio_file.save(temp_audio.name)
            temp_audio_path = temp_audio.name
        
        print(f"Audio saved: {temp_audio_path}")
        
        # Transcribe
        print("Transcribing...")
        transcript = transcribe_audio(temp_audio_path)
        print(f"Transcript: {transcript}")
        
        # Parse
        print("Parsing...")
        parsed_data = parse_with_gpt(transcript)
        print(f"Parsed: {json.dumps(parsed_data, indent=2)}")
        
        # Add to Airtable
        print(f"Adding to {parsed_data['table']} table...")
        airtable_result = add_to_airtable(
            parsed_data['table'],
            parsed_data['fields']
        )
        
        # Cleanup
        os.unlink(temp_audio_path)
        
        return jsonify({
            'success': True,
            'transcript': transcript,
            'parsed': parsed_data,
            'airtable_record_id': airtable_result['id'],
            'message': f"Added to {parsed_data['table']} table"
        }), 200, headers
    
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500, headers
```

**File 3: `upload_interface.html`**

[Download from the completed project - this is the web UI with recording button]

### 4.2 Deploy to Google Cloud

```bash
# Navigate to your folder
cd voice-to-airtable

# Deploy the function
gcloud functions deploy process-voice-note \
  --gen2 \
  --runtime=python311 \
  --region=us-central1 \
  --source=. \
  --entry-point=process_voice_note \
  --trigger-http \
  --allow-unauthenticated \
  --set-env-vars OPENAI_API_KEY="YOUR_OPENAI_KEY",AIRTABLE_TOKEN="YOUR_AIRTABLE_TOKEN",AIRTABLE_BASE_ID="YOUR_BASE_ID",TABLE_ID_TASKS="YOUR_TASKS_TABLE_ID",TABLE_ID_PROJECTS="YOUR_PROJECTS_TABLE_ID",TABLE_ID_IDEAS="YOUR_IDEAS_TABLE_ID" \
  --memory=512MB \
  --timeout=120s \
  --max-instances=10
```

**Replace:**
- `YOUR_OPENAI_KEY` with your OpenAI API key
- `YOUR_AIRTABLE_TOKEN` with your Airtable Personal Access Token
- `YOUR_BASE_ID` with your Airtable Base ID
- `YOUR_*_TABLE_ID` with each table's ID

**Save the function URL you get** - looks like:
`https://us-central1-yourproject.cloudfunctions.net/process-voice-note`

---

## Part 5: Deploy Web Interface (15 minutes)

### 5.1 Edit the HTML

Open `upload_interface.html` and find this line:
```javascript
const CLOUD_FUNCTION_URL = 'YOUR_CLOUD_FUNCTION_URL_HERE';
```

Replace with your actual function URL from Part 4.

### 5.2 Deploy to Firebase

```bash
# Install Firebase CLI
npm install -g firebase-tools

# Login
firebase login

# Initialize
firebase init hosting

# Answer prompts:
# - Public directory: public
# - Single-page app: N
# - Automatic builds: N

# Prepare files
mkdir public
cp upload_interface.html public/index.html

# Deploy
firebase deploy --only hosting
```

You'll get a URL like: `https://yourproject.web.app`

**This is your app URL - bookmark it on your phone!**

---

## Part 6: Use It! (2 minutes)

### On Your Phone

1. Open the Firebase URL on your phone
2. Bookmark it or "Add to Home Screen"
3. Tap "Tap to Record"
4. Speak your task: "Dentist appointment next Thursday, high priority"
5. Tap "Recording..." to stop
6. Wait 10-15 seconds
7. Check Airtable - your task is there!

### Voice Note Examples

**Tasks:**
- "Call dentist next Thursday, high priority"
- "Buy groceries tomorrow, medium priority"
- "Finish report by Friday, urgent"

**Projects:**
- "Website redesign project, starting next week, active status"
- "Q2 planning initiative, high priority"

**Ideas:**
- "Content idea about AI automation"
- "Learning topic: advanced Python"

---

## Customization Guide

### Adding More Tables

1. Create table in Airtable
2. Get table ID from URL
3. Add to `TABLE_IDS` dict in `main.py`
4. Update GPT system prompt with new table structure
5. Redeploy

### Changing Field Names

1. List your exact field names from Airtable
2. Update the GPT system prompt in `main.py` to match
3. Redeploy

### Adding More Languages

Change line in `transcribe_audio()`:
```python
language="en"  # Change to "es", "fr", "de", etc.
```

---

## Troubleshooting

### "Error: 401 Incorrect API key"
- OpenAI key is wrong or expired
- Check key at https://platform.openai.com/api-keys
- Ensure billing is enabled

### "Error: 422 Client Error"
- Field names don't match Airtable
- Check field names match exactly (case-sensitive)
- Update GPT prompt with correct field names

### "Container failed to start"
- Check Cloud Function logs: `gcloud functions logs read process-voice-note --limit=50`
- Usually a dependency issue - check `requirements.txt`

### "Microphone access denied"
- Need HTTPS (Firebase Hosting provides this)
- Grant microphone permission in browser

### "Nothing happens when I record"
- Check browser console (F12) for errors
- Verify Cloud Function URL is correct in HTML
- Check function is deployed: `gcloud functions list`

---

## Cost Optimization

**To minimize costs:**

1. **Use shorter voice notes** - Whisper charges per minute
2. **Batch similar tasks** - One voice note for multiple items
3. **Use simpler prompts** - Reduce GPT-4 token usage
4. **Set Cloud Function max instances** - Prevent runaway costs
5. **Monitor usage** in Google Cloud Console

**Expected costs:**
- 10 voice notes/day = ~$2.40/month
- 30 voice notes/day = ~$7.20/month
- 100 voice notes/day = ~$24/month

---

## Advanced Features

### Add WhatsApp Integration

Use Twilio WhatsApp API to send voice notes via WhatsApp instead of web interface.

### Add Confirmation Messages

Modify Cloud Function to send confirmation back (SMS, WhatsApp, email).

### Multi-User Support

- Add authentication to Cloud Function
- Create separate Airtable bases per user
- Use Firebase Auth for user management

### Offline Support

- Add service worker to web interface
- Queue voice notes when offline
- Sync when back online

---

## Security Best Practices

1. **Never commit API keys to Git**
   - Use environment variables
   - Add `.env` to `.gitignore`

2. **Rotate keys periodically**
   - Every 90 days for OpenAI
   - Every 180 days for Airtable

3. **Use least-privilege permissions**
   - Airtable token scoped to specific base
   - Cloud Function limited to specific APIs

4. **Monitor usage**
   - Set up billing alerts in Google Cloud
   - Track OpenAI usage at platform.openai.com

5. **For production use**
   - Add authentication to Cloud Function
   - Use Firebase Auth
   - Implement rate limiting

---

## FAQ

**Q: Can I use this for my team?**
A: Yes, but add authentication. Current setup is personal use only.

**Q: Does it work offline?**
A: No, requires internet for transcription. Can add offline queueing.

**Q: Can I use a different LLM?**
A: Yes, replace OpenAI calls with Anthropic Claude, Google Gemini, etc.

**Q: What about privacy?**
A: Voice data is sent to OpenAI for transcription. Self-host Whisper for full privacy.

**Q: Can I export this?**
A: Yes, Airtable has CSV/JSON export. Or use Airtable API to sync elsewhere.

---

## Next Steps

**You now have:**
✅ Voice-powered task management
✅ Automatic categorization
✅ Mobile-friendly interface
✅ ~$1/month operating cost

**Build on this:**
- Add more tables for different use cases
- Integrate with calendar, email, Slack
- Build dashboards in Airtable
- Create automations (recurring tasks, reminders)
- Add analytics (track productivity patterns)

---

## Resources

- [Airtable API Documentation](https://airtable.com/developers/web/api/introduction)
- [OpenAI Whisper Documentation](https://platform.openai.com/docs/guides/speech-to-text)
- [Google Cloud Functions Documentation](https://cloud.google.com/functions/docs)
- [Firebase Hosting Documentation](https://firebase.google.com/docs/hosting)

---

## Credits

Built by combining:
- OpenAI Whisper for transcription
- GPT-4 for intelligent parsing
- Google Cloud Functions for serverless hosting
- Airtable for data storage
- Firebase for web hosting

**Total setup time:** 1-2 hours
**Total cost:** ~$0.80-$2/month
**Time saved:** Hours per week

---

**Now go build it and reclaim your time! 🚀**
