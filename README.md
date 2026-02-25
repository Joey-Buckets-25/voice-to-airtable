# 🎙️ Voice to Airtable

**Speak your tasks. AI does the rest.**

A voice-powered task management system that transcribes, categorizes, and adds tasks to Airtable automatically using OpenAI Whisper and GPT-4.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![OpenAI](https://img.shields.io/badge/OpenAI-Whisper%20%2B%20GPT--4-412991.svg)
![Cost](https://img.shields.io/badge/cost-~%241%2Fmonth-green.svg)

---

## ⚡ Quick Demo

**Before:** 2-3 minutes to manually add a task to Airtable  
**After:** 15 seconds to speak it

```
You: "Dentist appointment next Thursday, high priority"

AI automatically creates:
✅ Task: Dentist appointment
✅ Due Date: 2026-02-20
✅ Priority: High
✅ Status: To Do
✅ Added to correct Airtable table
```

**Time saved per task:** ~2.5 minutes  
**Capture rate:** 30% → 100%  
**Mental friction:** Maximum → Zero

---

## 🎯 Features

- **🎤 Voice input** - Record from any device with a browser
- **🤖 AI transcription** - OpenAI Whisper (99%+ accuracy)
- **🧠 Smart categorization** - GPT-4 determines table, priority, dates
- **📅 Natural language dates** - "next Thursday" → 2026-02-20
- **📊 Structured data** - All fields auto-populated
- **📱 Mobile-first** - Works on any phone browser
- **💰 Cheap** - ~$0.80 per 100 voice notes
- **⚡ Fast** - 10-15 second end-to-end latency

---

## 🏗️ Architecture

```
Phone Browser → Firebase Hosting (Web UI)
                      ↓
              Cloud Function (GCP)
                      ↓
         ┌────────────┴────────────┐
         ↓                         ↓
  Whisper API              GPT-4 API
  (transcribe)            (parse + categorize)
         ↓                         ↓
         └────────────┬────────────┘
                      ↓
                 Airtable API
                (create record)
```

**Tech Stack:**
- **Frontend:** Vanilla JS (MediaRecorder API)
- **Backend:** Python 3.11 (Cloud Functions Gen2)
- **Transcription:** OpenAI Whisper API
- **Intelligence:** GPT-4 with structured outputs
- **Database:** Airtable (via REST API)
- **Hosting:** Firebase Hosting (static site)

---

## 📦 What's Included

```
voice-to-airtable/
├── src/
│   ├── main.py              # Cloud Function code
│   ├── requirements.txt     # Python dependencies
│   └── upload_interface.html # Web UI
├── docs/
│   ├── SETUP_GUIDE.md      # Complete setup instructions
│   ├── CUSTOMIZATION.md    # How to customize
│   └── TROUBLESHOOTING.md  # Common issues & fixes
├── examples/
│   ├── example_voice_notes.md
│   └── example_airtable_schema.json
├── .gitignore
├── LICENSE
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites

- Google Cloud account (free tier)
- OpenAI account with credits (~$5)
- Airtable account (free tier)
- Firebase account (free tier)
- Python 3.11+
- Node.js 18+
- gcloud CLI

### Installation (30 minutes)

**1. Clone the repository**

```bash
git clone https://github.com/yourusername/voice-to-airtable.git
cd voice-to-airtable
```

**2. Set up Airtable**

- Create a base with your tables (Tasks, Projects, Ideas, etc.)
- Get your Personal Access Token from [airtable.com/create/tokens](https://airtable.com/create/tokens)
- Get your Base ID and Table IDs from the URLs

**3. Set up OpenAI**

- Get API key from [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
- Add $5 credit for usage

**4. Deploy Cloud Function**

```bash
cd src

gcloud functions deploy process-voice-note \
  --gen2 \
  --runtime=python311 \
  --region=us-central1 \
  --source=. \
  --entry-point=process_voice_note \
  --trigger-http \
  --allow-unauthenticated \
  --set-env-vars OPENAI_API_KEY="YOUR_KEY",AIRTABLE_TOKEN="YOUR_TOKEN",AIRTABLE_BASE_ID="YOUR_BASE_ID",TABLE_ID_TASKS="YOUR_TABLE_ID" \
  --memory=512MB \
  --timeout=120s
```

**5. Deploy Web Interface**

```bash
# Install Firebase CLI
npm install -g firebase-tools

# Login and initialize
firebase login
firebase init hosting

# Deploy
mkdir public
cp upload_interface.html public/index.html
firebase deploy --only hosting
```

**6. Configure**

Edit `upload_interface.html` and replace `CLOUD_FUNCTION_URL` with your function URL.

**Full setup guide:** [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md)

---

## 💡 Usage Examples

### Basic Tasks

```
"Buy groceries tomorrow, medium priority"
→ Tasks table: Due: 2026-02-13, Priority: Medium

"Call dentist next Thursday, urgent"
→ Tasks table: Due: 2026-02-20, Priority: Urgent
```

### Projects

```
"Website redesign project, starting next week, high priority"
→ Projects table: Start: 2026-02-17, Status: Planning, Priority: High
```

### Ideas

```
"Content idea about voice automation for LinkedIn"
→ Ideas table: Category: Content, Notes: Full transcript
```

### Smart Date Parsing

The system understands:
- `today` → 2026-02-12
- `tomorrow` → 2026-02-13
- `next week` → 2026-02-19
- `next Thursday` → 2026-02-20
- `end of month` → 2026-02-28

---

## 💰 Cost Breakdown

**Per 100 voice notes (30 seconds average):**

| Service | Usage | Cost |
|---------|-------|------|
| Whisper API | 50 minutes | $0.30 |
| GPT-4 API | ~50K tokens | $0.50 |
| Cloud Functions | 100 calls | FREE* |
| Firebase Hosting | <1GB | FREE* |
| **Total** | | **$0.80** |

*Free tier includes 2M function calls/month and 10GB hosting

**Scaling:**
- 300 notes/month = $2.40
- 1,000 notes/month = $8.00
- 10,000 notes/month = $80.00

---

## 🎨 Customization

### Add More Tables

1. Create table in Airtable
2. Get table ID
3. Add to `TABLE_IDS` in `main.py`
4. Update GPT prompt with table structure
5. Redeploy

### Change Field Names

Edit the GPT system prompt in `main.py` to match your exact field names (case-sensitive).

### Multi-Language Support

Change `language="en"` in `transcribe_audio()` to:
- `"es"` (Spanish)
- `"fr"` (French)
- `"de"` (German)
- [50+ languages supported](https://platform.openai.com/docs/guides/speech-to-text)

### Custom Parsing Logic

Modify `parse_with_gpt()` to add:
- Custom field extraction
- Business logic
- Validation rules
- Default values

**Full customization guide:** [docs/CUSTOMIZATION.md](docs/CUSTOMIZATION.md)

---

## 🐛 Troubleshooting

### Common Issues

**"Error: 401 Incorrect API key"**
- Check OpenAI key is correct
- Ensure billing is enabled

**"Error: 422 Unprocessable Entity"**
- Field names must match Airtable exactly
- Check spelling and capitalization

**Microphone not working**
- HTTPS required (Firebase provides this)
- Grant permission in browser

**Function timeout**
- Keep voice notes under 60 seconds
- Check Cloud Function logs

**Full troubleshooting guide:** [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)

---

## 🔒 Security

**Best Practices:**

- ✅ API keys stored as environment variables (never in code)
- ✅ Airtable token scoped to single base
- ✅ Cloud Function has minimal permissions
- ✅ CORS configured for specific domain
- ✅ No PII stored in logs

**For Production:**

- Add authentication (Firebase Auth)
- Implement rate limiting
- Use Secret Manager for keys
- Enable audit logging
- Add request validation

---

## 🤝 Contributing

Contributions welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

**Ways to contribute:**

- 🐛 Report bugs
- 💡 Suggest features
- 📖 Improve documentation
- 🔧 Submit pull requests
- ⭐ Star the repo

---

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details.

You are free to:
- ✅ Use commercially
- ✅ Modify
- ✅ Distribute
- ✅ Use privately

---

## 🙏 Acknowledgments

Built with:
- [OpenAI Whisper](https://openai.com/research/whisper) - Speech recognition
- [OpenAI GPT-4](https://openai.com/gpt-4) - Natural language understanding
- [Airtable](https://airtable.com) - Database & API
- [Google Cloud Functions](https://cloud.google.com/functions) - Serverless compute
- [Firebase Hosting](https://firebase.google.com/products/hosting) - Static hosting

---

## 📊 Project Stats

- **Setup time:** 1-2 hours
- **Monthly cost:** ~$1
- **Time saved:** Hours per week
- **Lines of code:** ~300
- **Dependencies:** 4 Python packages
- **Supported languages:** 50+
- **Average latency:** 10-15 seconds

---

## 🗺️ Roadmap

- [ ] WhatsApp integration
- [ ] Multi-user support with authentication
- [ ] Offline mode with sync
- [ ] Analytics dashboard
- [ ] Mobile app (React Native)
- [ ] Self-hosted Whisper option
- [ ] Batch processing
- [ ] Email/SMS confirmations
- [ ] Integration with Google Calendar
- [ ] Zapier webhook support

---

## 💬 Support

- **Issues:** [GitHub Issues](https://github.com/Joey-Buckets-25/voice-to-airtable/issues)
- **Discussions:** [GitHub Discussions](https://github.com/Joey-Buckets-25/voice-to-airtable/discussions)
- **LinkedIn:** [Your Profile](https://linkedin.com/in/joe-robson-88742b80/)

---

## ⭐ Star History

If this project helped you, please star it! It helps others discover it.

---

## 📸 Screenshots

### Web Interface
![Web Interface](docs/images/web-interface.png)

### Recording
![Recording](docs/images/recording.png)

### Success
![Success](docs/images/success.png)

### Airtable Result
![Airtable](docs/images/airtable-result.png)

---

**Built by [Joe Robson](https://trygraft.co.uk)**

*Reclaim your time. Speak your tasks. Let AI do the rest.* ✨

---

[![Star on GitHub](https://img.shields.io/github/stars/yourusername/voice-to-airtable?style=social)](https://github.com/Joey-Buckets-25/voice-to-airtable)
[![Follow on LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-blue)](https://linkedin.com/in/joe-robson-88742b80/)
