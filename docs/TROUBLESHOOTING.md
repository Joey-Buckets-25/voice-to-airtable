# Troubleshooting Guide

This guide covers common issues and their solutions.

## Table of Contents

- [Deployment Issues](#deployment-issues)
- [API Errors](#api-errors)
- [Audio/Recording Issues](#audiorecording-issues)
- [Airtable Integration](#airtable-integration)
- [Performance Issues](#performance-issues)

---

## Deployment Issues

### Error: "gcloud command not found"

**Problem:** gcloud CLI is not installed or not in PATH

**Solution:**
```bash
# Download and install gcloud CLI
# https://cloud.google.com/sdk/docs/install

# After installation, initialize:
gcloud init
```

### Error: "Billing account not found"

**Problem:** Google Cloud project doesn't have billing enabled

**Solution:**
1. Go to https://console.cloud.google.com/billing
2. Link a billing account to your project
3. Free tier is sufficient for most use cases

### Error: "APIs not enabled"

**Problem:** Required Google Cloud APIs are not enabled

**Solution:**
```bash
gcloud services enable cloudfunctions.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
```

### Error: "Container failed to start"

**Problem:** Usually a dependency or code issue

**Solution:**
```bash
# Check Cloud Function logs
gcloud functions logs read process-voice-note --region=us-central1 --limit=50

# Common fixes:
# 1. Check requirements.txt has correct versions
# 2. Verify main.py has no syntax errors
# 3. Ensure entry point name matches (process_voice_note)
```

---

## API Errors

### Error: "401 Incorrect API key provided"

**Problem:** OpenAI API key is invalid or expired

**Solution:**
1. Check key at https://platform.openai.com/api-keys
2. Ensure billing is enabled
3. Create new key if needed
4. Redeploy with correct key:
   ```bash
   gcloud functions deploy process-voice-note --update-env-vars OPENAI_API_KEY="new_key_here"
   ```

### Error: "429 Rate limit exceeded"

**Problem:** Too many requests to OpenAI API

**Solution:**
1. Wait 60 seconds and try again
2. Check rate limits: https://platform.openai.com/account/rate-limits
3. Consider upgrading tier if hitting limits frequently
4. Implement client-side rate limiting

### Error: "422 Unprocessable Entity" (Airtable)

**Problem:** Field names don't match Airtable schema exactly

**Solution:**
1. Check Airtable table field names (case-sensitive!)
2. Update GPT system prompt in `main.py` to match exactly
3. Common issues:
   - "Name" vs "Task Name"
   - "Due Date" vs "DueDate"
   - "Priority" vs "priority"
4. Redeploy after fixing

---

## Audio/Recording Issues

### Error: "Microphone access denied"

**Problem:** Browser doesn't have microphone permission

**Solution:**
1. Grant permission when browser prompts
2. Check browser settings:
   - Chrome: Settings → Privacy → Site Settings → Microphone
   - Firefox: about:permissions
3. Ensure site is HTTPS (Firebase hosting provides this)

### Error: "MediaRecorder not supported"

**Problem:** Browser doesn't support MediaRecorder API

**Solution:**
- Use modern browser (Chrome, Firefox, Edge, Safari 14.1+)
- Update browser to latest version
- Mobile: Use Chrome or Safari (not in-app browsers)

### Recording produces no audio

**Problem:** Microphone not working or wrong input selected

**Solution:**
1. Test microphone in another app
2. Check OS permissions:
   - Windows: Settings → Privacy → Microphone
   - Mac: System Preferences → Security → Microphone
   - Android: Settings → Apps → Permissions
   - iOS: Settings → Privacy → Microphone
3. Try different microphone if available

### Audio file too large

**Problem:** Recording is too long (>1 minute)

**Solution:**
- Keep voice notes under 60 seconds
- Split long content into multiple notes
- Increase timeout in Cloud Function if needed:
  ```bash
  gcloud functions deploy process-voice-note --timeout=180s
  ```

---

## Airtable Integration

### Error: "Invalid authentication credentials"

**Problem:** Airtable token is wrong or expired

**Solution:**
1. Generate new Personal Access Token at https://airtable.com/create/tokens
2. Ensure token has correct scopes:
   - `data.records:read`
   - `data.records:write`
   - `schema.bases:read`
3. Token must have access to your specific base
4. Redeploy with new token

### Fields not populating correctly

**Problem:** GPT is extracting data but Airtable rejects it

**Solutions:**

**1. Field type mismatch:**
```
Example: Sending "High" to a Number field
Fix: Ensure Airtable field types match the data being sent
```

**2. Required fields missing:**
```
Check Airtable table settings for required fields
Modify GPT prompt to always include these fields
```

**3. Invalid select options:**
```
Example: GPT returns "Urgent" but Airtable only has "High"
Fix: Update GPT prompt with exact Airtable options
```

### Records created but data is wrong

**Problem:** GPT is categorizing or parsing incorrectly

**Solution:**
1. Check Cloud Function logs to see what GPT returned:
   ```bash
   gcloud functions logs read process-voice-note --limit=20
   ```
2. Improve GPT prompt in `main.py`:
   - Add more examples
   - Be more specific about field mappings
   - Include edge cases
3. Test with various voice notes
4. Iterate on prompt until accurate

---

## Performance Issues

### Slow response time (>30 seconds)

**Possible causes:**
1. Cold start (first request after idle): 2-5 seconds extra
2. Long audio file: Whisper processes ~5x real-time
3. Network latency
4. API throttling

**Solutions:**
- Keep audio under 30 seconds for fastest results
- Use `--min-instances=1` to avoid cold starts (costs more)
- Choose closest region to your location
- Check network speed

### Function timeout

**Problem:** Function times out before completing

**Solution:**
```bash
# Increase timeout (default is 60s, max is 540s)
gcloud functions deploy process-voice-note --timeout=180s
```

### High costs

**Problem:** Spending more than expected

**Solution:**
1. Check usage:
   - OpenAI: https://platform.openai.com/usage
   - Google Cloud: https://console.cloud.google.com/billing
2. Optimize:
   - Shorter voice notes = less Whisper cost
   - Simpler GPT prompts = fewer tokens
   - Set max instances to prevent runaway costs:
     ```bash
     gcloud functions deploy process-voice-note --max-instances=5
     ```
3. Set up billing alerts in Google Cloud Console

---

## Common Questions

### Q: Why is transcription inaccurate?

**A:** 
- Speak clearly and at normal pace
- Reduce background noise
- Check microphone quality
- Ensure language setting matches your speech
- Whisper is 99%+ accurate in good conditions

### Q: Can I use this offline?

**A:**
Not currently. Requires internet for:
- Whisper API (transcription)
- GPT-4 API (parsing)
- Airtable API (storage)

Consider self-hosting Whisper for offline transcription.

### Q: How do I add more tables?

**A:**
1. Create table in Airtable
2. Get table ID from URL
3. Add to `TABLE_IDS` in `main.py`
4. Update GPT system prompt with table structure
5. Redeploy

See [CUSTOMIZATION.md](CUSTOMIZATION.md) for details.

### Q: Can I use a different LLM?

**A:**
Yes! Replace OpenAI calls in `parse_with_gpt()` with:
- Anthropic Claude
- Google Gemini
- Mistral
- Any LLM with JSON output mode

### Q: Is my data secure?

**A:**
- Audio sent to OpenAI (transcription)
- Transcript sent to OpenAI (parsing)
- Data sent to Airtable (storage)
- All transmitted via HTTPS
- Audio files deleted after processing
- No PII stored in Cloud Function logs

For maximum security, self-host Whisper.

---

## Still Having Issues?

1. **Check logs:**
   ```bash
   gcloud functions logs read process-voice-note --region=us-central1 --limit=100
   ```

2. **Test components individually:**
   - Test Airtable API directly with curl
   - Test OpenAI API with sample code
   - Test Cloud Function with sample request

3. **Open an issue:**
   https://github.com/yourusername/voice-to-airtable/issues

Include:
- Error message (full text)
- Cloud Function logs
- Steps to reproduce
- Environment details (OS, browser, etc.)

---

## Debug Mode

Enable verbose logging:

```python
# In main.py, add at the top:
import logging
logging.basicConfig(level=logging.DEBUG)
```

Redeploy and check logs for detailed information.

---

**Need more help?** Join the discussions: https://github.com/yourusername/voice-to-airtable/discussions
