"""MailLens - email summarizer. Runs in demo mode until Google keys are added to .env"""
import base64, os, re
from collections import Counter
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from functools import wraps
from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request, session

load_dotenv()
os.environ.setdefault("OAUTHLIB_INSECURE_TRANSPORT", "1")  # allow http://localhost
os.environ.setdefault("OAUTHLIB_RELAX_TOKEN_SCOPE", "1")
CID, CSEC = os.getenv("GOOGLE_CLIENT_ID"), os.getenv("GOOGLE_CLIENT_SECRET")
LIVE = bool(CID and CSEC)
TZ = os.getenv("TIMEZONE", "Asia/Kolkata")
APP_NAME = os.getenv("APP_NAME", "MailLens")  # change the app name here
REDIRECT = os.getenv("REDIRECT_URI", "http://localhost:5000/callback")
SCOPES = ["openid", "https://www.googleapis.com/auth/userinfo.email",
          "https://www.googleapis.com/auth/userinfo.profile",
          "https://www.googleapis.com/auth/gmail.readonly",
          "https://www.googleapis.com/auth/calendar.events"]
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-only-change-me")

# ---------- Google helpers ----------
def flow(state=None):
    from google_auth_oauthlib.flow import Flow
    cfg = {"web": {"client_id": CID, "client_secret": CSEC,
                   "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                   "token_uri": "https://oauth2.googleapis.com/token"}}
    return Flow.from_client_config(cfg, scopes=SCOPES, redirect_uri=REDIRECT, state=state)

def service(name, ver):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    c = Credentials(**session["tok"], token_uri="https://oauth2.googleapis.com/token",
                    client_id=CID, client_secret=CSEC, scopes=SCOPES)
    return build(name, ver, credentials=c, cache_discovery=False)

def body_text(p):
    data = p.get("body", {}).get("data")
    dec = lambda x: base64.urlsafe_b64decode(x).decode("utf-8", "ignore")
    if p.get("mimeType") == "text/plain" and data:
        return dec(data)
    for part in p.get("parts", []):
        t = body_text(part)
        if t:
            return t
    if p.get("mimeType") == "text/html" and data:
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", dec(data))).strip()
    return ""

def gmail_fetch(days, limit=40):
    svc = service("gmail", "v1")
    msgs = svc.users().messages().list(userId="me", q=f"newer_than:{days}d", maxResults=limit).execute().get("messages", [])
    out = []
    for m in msgs:
        d = svc.users().messages().get(userId="me", id=m["id"], format="full").execute()
        h = {x["name"].lower(): x["value"] for x in d["payload"]["headers"]}
        when = parsedate_to_datetime(h["date"]).isoformat() if "date" in h else ""
        out.append({"id": m["id"], "from": h.get("from", ""), "subject": h.get("subject", "(no subject)"),
                    "date": when, "body": body_text(d["payload"]) or d.get("snippet", "")})
    return out

from demo_data import demo_emails  # noqa: E402

# ---------- Date / time extraction ----------
MON = "jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec"
DATE_RE = re.compile(rf"\b(?:(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?({MON})[a-z]*|({MON})[a-z]*\s+(\d{{1,2}})(?:st|nd|rd|th)?)(?:,?\s+(\d{{4}}))?|\b(\d{{1,2}})[/-](\d{{1,2}})[/-](\d{{4}})\b", re.I)
TIME_RE = re.compile(r"\b(\d{1,2})(?::(\d{2}))?\s*([ap])\.?m\b", re.I)

def find_event(subject, body, sent):
    m = DATE_RE.search(body) or DATE_RE.search(subject)
    if not m:
        return None
    ref = datetime.fromisoformat(sent) if sent else datetime.now()
    try:
        if m.group(6):
            day, mon, yr = int(m.group(6)), int(m.group(7)), int(m.group(8))  # dd/mm/yyyy
        else:
            day = int(m.group(1) or m.group(4))
            mon = MON.split("|").index((m.group(2) or m.group(3)).lower()[:3]) + 1
            yr = int(m.group(5) or ref.year)
        date = datetime(yr, mon, day)
    except ValueError:
        return None
    if not (m.group(5) or m.group(8)) and date.date() < ref.date():
        date = date.replace(year=date.year + 1)
    times = [date.replace(hour=int(t.group(1)) % 12 + (12 if t.group(3).lower() == "p" else 0), minute=int(t.group(2) or 0))
             for t in TIME_RE.finditer(body) if int(t.group(1)) <= 12]
    if times:
        end = times[1] if len(times) > 1 and times[1] > times[0] else times[0] + timedelta(hours=1)
        return {"title": subject, "start": times[0].isoformat(), "end": end.isoformat(), "allDay": False}
    return {"title": subject, "start": date.date().isoformat(), "end": (date + timedelta(days=1)).date().isoformat(), "allDay": True}

# ---------- Priority + summary ----------
def stem(k):
    k = k.lower()
    return k[:-1] if len(k) > 3 and k.endswith("s") else k

def enrich(e, kws):
    s, b = (e["subject"] + " " + e["from"]).lower(), e["body"].lower()
    count = lambda k, t: len(re.findall(rf"\b{re.escape(stem(k))}\w*", t))
    hits = {k: 3 * count(k, s) + count(k, b) for k in kws}
    hits = dict(sorted(((k, v) for k, v in hits.items() if v), key=lambda x: -x[1]))
    tot = sum(hits.values())
    e.update(matches=list(hits), score=tot, event=find_event(e["subject"], e["body"], e["date"]),
             priority="high" if tot >= 6 else "medium" if tot >= 2 else "low" if tot else "none",
             snippet=re.sub(r"\s+", " ", e["body"])[:140])
    return e

def summarize(subject, text, n=3):
    if os.getenv("ANTHROPIC_API_KEY"):
        try:
            import anthropic
            r = anthropic.Anthropic().messages.create(
                model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"), max_tokens=300,
                messages=[{"role": "user", "content": f"Summarize this email in 3 short bullets, each line starting with '- '. Include any dates, times, amounts or required actions.\n\nSubject: {subject}\n\n{text[:6000]}"}])
            b = [l[2:].strip() for l in r.content[0].text.splitlines() if l.startswith("- ")]
            if b:
                return b
        except Exception:
            pass  # fall back to the offline summarizer
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(s.strip()) > 25]
    if not sents:
        return [text.strip()[:200] or subject]
    freq = Counter(re.findall(r"[a-z]{4,}", text.lower()))
    def score(i, s):
        w = re.findall(r"[a-z]{4,}", s.lower())
        return (sum(freq[x] for x in w) / (len(w) ** .5 + 1) + (3 if DATE_RE.search(s) or TIME_RE.search(s) else 0)
                + (1 if re.search(r"\d", s) else 0) + (2 if i == 0 else 0))
    top = sorted(sorted(range(len(sents)), key=lambda i: -score(i, sents[i]))[:n])
    return [sents[i] for i in top]

# ---------- Routes ----------
def need_login(f):
    @wraps(f)
    def w(*a, **k):
        return f(*a, **k) if session.get("user") else (jsonify(error="login required"), 401)
    return w

@app.route("/")
def index():
    return render_template("index.html", user=session.get("user"), live=LIVE, app_name=APP_NAME)

@app.route("/login")
def login():
    if not LIVE:
        session["user"] = {"name": "Demo Student", "email": "demo@mitwpu.edu.in", "demo": True}
        return redirect("/")
    f = flow()
    url, state = f.authorization_url(access_type="offline", prompt="consent")
    session["state"], session["cv"] = state, f.code_verifier
    return redirect(url)

@app.route("/callback")
def callback():
    f = flow(session.get("state"))
    f.code_verifier = session.get("cv")
    f.fetch_token(authorization_response=request.url)
    session["tok"] = {"token": f.credentials.token, "refresh_token": f.credentials.refresh_token}
    info = service("oauth2", "v2").userinfo().get().execute()
    session["user"] = {"name": info.get("name", ""), "email": info.get("email", "")}
    return redirect("/")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.get("/api/emails")
@need_login
def emails():
    days = max(1, min(int(request.args.get("days", 7)), 60))
    kws = [k.strip() for k in request.args.get("kw", "").split(",") if k.strip()]
    raw = demo_emails(days) if session["user"].get("demo") else gmail_fetch(days)
    out = [enrich(e, kws) for e in raw]
    out.sort(key=lambda e: e["date"], reverse=True)
    out.sort(key=lambda e: -e["score"])  # stable: priority first, newest first inside each tier
    return jsonify(out)

@app.post("/api/summary")
@need_login
def summary():
    j = request.json
    return jsonify(bullets=summarize(j.get("subject", ""), j.get("body", "")))

@app.post("/api/calendar")
@need_login
def calendar():
    ev = request.json
    if session["user"].get("demo"):
        return jsonify(ok=True, demo=True)
    k = "date" if ev["allDay"] else "dateTime"
    res = service("calendar", "v3").events().insert(calendarId="primary", body={
        "summary": ev["title"], "description": f"Added by {APP_NAME}",
        "start": {k: ev["start"], "timeZone": TZ}, "end": {k: ev["end"], "timeZone": TZ}}).execute()
    return jsonify(ok=True, link=res.get("htmlLink"))

@app.errorhandler(Exception)
def oops(e):
    if request.path.startswith("/api"):
        return jsonify(error=str(e)), 500
    raise e

if __name__ == "__main__":
    print("Mode:", "LIVE (Google)" if LIVE else "DEMO (no Google keys found)")
    app.run(port=5000, debug=True)
