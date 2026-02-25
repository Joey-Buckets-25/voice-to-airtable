# Customization Guide

This guide shows you how to customize Voice to Airtable for your specific needs.

## Table of Contents

- [Adding Tables](#adding-tables)
- [Customizing Fields](#customizing-fields)
- [Language Support](#language-support)
- [Custom Parsing Logic](#custom-parsing-logic)
- [UI Customization](#ui-customization)
- [Advanced Features](#advanced-features)

---

## Adding Tables

### Step 1: Create Table in Airtable

Create a new table with your desired fields.

### Step 2: Get Table ID

1. Open the table in Airtable
2. Look at the URL: `airtable.com/appXXX/tblYYYYYYYYYYYY/...`
3. Copy the `tblYYYYYYYYYYYY` part

### Step 3: Update main.py

Add your table to the `TABLE_IDS` dictionary:

```python
TABLE_IDS = {
    'tasks': os.environ.get('TABLE_ID_TASKS'),
    'projects': os.environ.get('TABLE_ID_PROJECTS'),
    'ideas': os.environ.get('TABLE_ID_IDEAS'),
    'meetings': os.environ.get('TABLE_ID_MEETINGS'),  # NEW
}
```

### Step 4: Update GPT Prompt

Add your table structure to the system prompt in `parse_with_gpt()`:

```python
system_prompt = """...

MEETINGS table (for scheduled meetings):
- Name (meeting title)
- Date (meeting date)
- Time (meeting time)
- Attendees (who's attending)
- Notes (agenda or notes)

...
"""
```

### Step 5: Update Environment Variables

Add to your `.env` file:

```
TABLE_ID_MEETINGS=tblYourTableID
```

### Step 6: Redeploy

```bash
gcloud functions deploy process-voice-note \
  --update-env-vars TABLE_ID_MEETINGS="tblYourTableID"
```

---

## Customizing Fields

### Changing Field Names

If your Airtable fields have different names, update the GPT prompt:

**Your Airtable:**
- "Task Description" (not "Name")
- "Deadline" (not "Due Date")

**Update prompt:**
```python
TASKS table:
- Task Description (what needs to be done)
- Deadline (when it's due)
- Priority: High, Medium, Low
```

### Adding New Fields

**1. Add field in Airtable**

Example: Add "Tags" field (multi-select)

**2. Update GPT prompt:**
```python
TASKS table:
- Name
- Status
- Priority
- Due Date
- Tags (categories like: urgent, personal, work)  # NEW
```

**3. Test:**
```
Voice: "Buy groceries tomorrow, personal tag, medium priority"
Result: Tags = ["personal"]
```

### Custom Field Types

**Formulas:**
Airtable formulas are auto-calculated, no changes needed.

**Linked Records:**
Currently not supported. Would need custom logic:

```python
# Example: Link to People table
if 'Assigned To' in fields:
    person_name = fields['Assigned To']
    # Query People table to get record ID
    person_id = get_person_id(person_name)
    fields['Assigned To'] = [person_id]
```

---

## Language Support

### Change Primary Language

Edit `transcribe_audio()` in `main.py`:

```python
def transcribe_audio(audio_file_path: str) -> str:
    with open(audio_file_path, 'rb') as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            language="es"  # Change to: es, fr, de, ja, etc.
        )
    return transcript.text
```

**Supported languages:** [50+ languages](https://github.com/openai/whisper#available-models-and-languages)

### Multi-Language Support

Auto-detect language (let Whisper decide):

```python
language=None  # Auto-detect
```

Or detect and route to language-specific prompts:

```python
def detect_language(transcript):
    # Use GPT to detect language
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": f"What language is this? Reply with just the 2-letter code: {transcript}"}]
    )
    return response.choices[0].message.content.strip()

# Then use language-specific prompts
if detect_language(transcript) == "es":
    system_prompt = spanish_prompt
elif detect_language(transcript) == "fr":
    system_prompt = french_prompt
```

---

## Custom Parsing Logic

### Adding Business Rules

Example: Auto-assign high-priority tasks to specific person

```python
def parse_with_gpt(transcript: str) -> dict:
    result = ... # existing GPT call
    
    # Custom logic
    if result['table'] == 'tasks' and result['fields'].get('Priority') == 'High':
        result['fields']['Assigned To'] = 'Manager'
    
    return result
```

### Smart Defaults

Set defaults based on patterns:

```python
# If no priority mentioned, infer from keywords
if 'Priority' not in fields:
    if any(word in transcript.lower() for word in ['urgent', 'asap', 'critical']):
        fields['Priority'] = 'High'
    elif any(word in transcript.lower() for word in ['whenever', 'sometime', 'eventually']):
        fields['Priority'] = 'Low'
    else:
        fields['Priority'] = 'Medium'
```

### Validation

Add validation before sending to Airtable:

```python
def validate_fields(table: str, fields: dict) -> dict:
    if table == 'tasks':
        # Ensure required fields
        if 'Name' not in fields:
            raise ValueError("Task must have a name")
        
        # Ensure valid values
        valid_priorities = ['High', 'Medium', 'Low']
        if fields.get('Priority') not in valid_priorities:
            fields['Priority'] = 'Medium'
    
    return fields
```

---

## UI Customization

### Change Colors/Styling

Edit `upload_interface.html`:

```css
/* Change gradient background */
background: linear-gradient(135deg, #your-color-1 0%, #your-color-2 100%);

/* Change button color */
.record-button {
    background: linear-gradient(135deg, #your-color-3 0%, #your-color-4 100%);
}
```

### Add Branding

```html
<div class="container">
    <img src="your-logo.png" alt="Logo" style="width: 100px; margin-bottom: 20px;">
    <h1>🎙️ Your Company Voice Assistant</h1>
    ...
</div>
```

### Custom Instructions

Edit the "How to use" section:

```html
<div class="instructions">
    <strong>📝 Custom Instructions:</strong>
    1. Your instruction here<br>
    2. Another instruction<br>
    3. Specific to your workflow
</div>
```

---

## Advanced Features

### Email Notifications

Send email when task is added:

```python
from google.cloud import tasks_v2

def send_notification(result):
    # Use SendGrid, Mailgun, or Gmail API
    send_email(
        to="your@email.com",
        subject=f"New task added: {result['fields']['Name']}",
        body=f"Task details: {json.dumps(result, indent=2)}"
    )

# Call in process_voice_note after add_to_airtable
```

### Slack Integration

Post to Slack channel:

```python
import requests

def post_to_slack(result):
    webhook_url = os.environ.get('SLACK_WEBHOOK_URL')
    requests.post(webhook_url, json={
        "text": f"New {result['table']}: {result['fields']['Name']}"
    })
```

### Recurring Tasks

Automatically create recurring instances:

```python
def handle_recurring(fields):
    if fields.get('Recurrence') == 'Weekly':
        # Create next week's instance
        next_fields = fields.copy()
        next_fields['Due Date'] = add_days(fields['Due Date'], 7)
        add_to_airtable('tasks', next_fields)
```

### Analytics

Track usage patterns:

```python
def log_analytics(transcript, result):
    # Log to BigQuery, Cloud Logging, or analytics service
    analytics_data = {
        'timestamp': datetime.now().isoformat(),
        'table': result['table'],
        'confidence': result['confidence'],
        'transcript_length': len(transcript)
    }
    # Send to your analytics platform
```

---

## Performance Optimization

### Reduce Costs

**1. Shorter prompts:**
```python
# Minimal prompt (fewer tokens = lower cost)
system_prompt = """Parse this voice note.
Return JSON: {"table": "tasks|projects|ideas", "fields": {...}}
"""
```

**2. Cache common patterns:**
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def parse_common_phrases(transcript):
    # Cache results for common phrases
    pass
```

### Improve Speed

**1. Use GPT-4o-mini for simple tasks:**
```python
model = "gpt-4o-mini"  # Faster and cheaper for simple parsing
```

**2. Parallel processing:**
```python
import asyncio

async def process_multiple():
    tasks = [
        transcribe_audio(audio1),
        transcribe_audio(audio2)
    ]
    results = await asyncio.gather(*tasks)
```

---

## Configuration File

Create a `config.json` for easy customization:

```json
{
  "tables": {
    "tasks": {
      "table_id": "tblXXX",
      "default_status": "To Do",
      "required_fields": ["Name", "Priority"]
    },
    "projects": {
      "table_id": "tblYYY",
      "default_status": "Planning"
    }
  },
  "settings": {
    "language": "en",
    "max_audio_length": 60,
    "notifications": ["email", "slack"]
  }
}
```

Load in `main.py`:

```python
import json

with open('config.json') as f:
    config = json.load(f)

TABLE_IDS = {k: v['table_id'] for k, v in config['tables'].items()}
```

---

## Testing Customizations

Create test cases:

```python
def test_custom_parsing():
    transcript = "Buy groceries tomorrow, high priority"
    result = parse_with_gpt(transcript)
    
    assert result['table'] == 'tasks'
    assert result['fields']['Priority'] == 'High'
    assert 'Due Date' in result['fields']
    
    print("✅ Test passed")
```

---

## Questions?

Open an issue: https://github.com/yourusername/voice-to-airtable/issues

Or start a discussion: https://github.com/yourusername/voice-to-airtable/discussions
