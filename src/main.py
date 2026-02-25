"""
Voice to Airtable Automation
Transcribes audio using Whisper, parses with GPT-4, adds to Airtable
Updated with correct field names for Joe's tables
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

# Table IDs
TABLE_IDS = {
    'content': os.environ.get('TABLE_ID_CONTENT'),
    'learning': os.environ.get('TABLE_ID_LEARNING'),
    'edu_video': os.environ.get('TABLE_ID_EDU_VIDEO'),
    'life': os.environ.get('TABLE_ID_LIFE'),
    'work': os.environ.get('TABLE_ID_WORK')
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
    elif 'next month' in date_str:
        return (today + timedelta(days=30)).strftime('%Y-%m-%d')
    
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

Analyze the transcript and extract ONLY the fields that exist in each table:

EDU_VIDEO table (videos to watch):
- Name (video title/description) 
- Notes (why watch it, what to learn)
- Status: Todo, In Progress, Done

CONTENT table (Graft Content - content you CREATE):
- Name (title)
- Status: Idea, Research, Drafting, Review, Scheduled, Published
- Platform (e.g., LinkedIn, YouTube)
- Format (e.g., Post, Video, Article)
- Target Date
- Priority: High, Medium, Low
- Notes

LEARNING table (Learning & Education Items - courses/papers/books):
- Name
- Type: Course, Paper, Book, Project, Video Series, Documentation
- Status: Planned, In Progress, Completed, On Hold
- Topic Area (e.g., LLM Architecture, RAG, etc.)
- Priority: High, Medium, Low
- Start Date
- End Date
- Target Completion
- Progress (0-100)
- Study Hours
- Resources
- Key Takeaway (singular)

LIFE table (Life Admin Tasks):
- Name
- Category: Investments, Taxes, Health, DIY, Vehicle, Finance, General
- Type: One-off Task, Recurring Task, Project
- Status: To Do, In Progress, Waiting, Done
- Due Date
- Recurrence: None, Weekly, Monthly, Quarterly, Annually
- Priority: Urgent, Important, Normal
- Time Required: <30min, 30min-1hr, 1-3hrs, 3+ hrs
- Notes

WORK table (Graft Tasks):
- Name
- Type: Campaign, Client Project, Internal Task, Team Coordination
- Status: Planning, Active, Monitoring, On Hold, Completed
- Priority: Critical, High, Normal
- Client Category
- Budget GBP
- Team Member
- Start Date
- End Date
- Next Action
- Performance Notes

Return JSON:
{
    "table": "content|learning|edu_video|life|work",
    "fields": {
        "Name": "...",
        ... other fields ...
    },
    "confidence": "high|medium|low",
    "reasoning": "why this table"
}

Rules:
- Use EXACT field names as shown above
- Dates in YYYY-MM-DD format
- Today is """ + datetime.now().strftime('%Y-%m-%d') + """
- Default Status: edu_video="Todo", content="Idea", learning="Planned", life="To Do", work="Planning"
- If info missing, use sensible defaults or omit
- EDU_VIDEO = videos you WATCH (e.g., "watch Karpaty lecture")
- CONTENT = content you CREATE (e.g., "LinkedIn post about...")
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
            for date_field in ['Target Date', 'Due Date', 'Start Date', 'End Date', 'Target Completion']:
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
