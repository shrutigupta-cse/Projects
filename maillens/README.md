# MailLens – email summarizer

Google login · filter by days · colour-coded priority keywords · Summary · Add to Google Calendar.

## Run (demo mode – no keys needed)
```
python -m venv venv && venv\Scripts\activate      # Windows  (Mac/Linux: source venv/bin/activate)
pip install flask python-dotenv
python app.py
```
Open **http://localhost:5000** (use `localhost`, not 127.0.0.1) → "Continue in demo mode".

## Go live with your real Gmail
1. console.cloud.google.com → new project → enable **Gmail API** and **Google Calendar API**.
2. OAuth consent screen → External → add your Gmail as a **Test user**.
3. Credentials → Create **OAuth client ID** (Web app) → Authorized redirect URI: `http://localhost:5000/callback`.
4. `copy .env.example .env`, paste the client ID + secret, then `pip install -r requirements.txt` and rerun.
5. Optional: add `ANTHROPIC_API_KEY` to `.env` for AI-written summaries.

## How it works
- Keyword hits score each email (subject/sender count 3x, body 1x) → High / Medium / Low, sorted best-first. Each keyword has its own colour.
- "Add to Calendar" is enabled only when a date is found in the email (time optional → otherwise all-day event).
