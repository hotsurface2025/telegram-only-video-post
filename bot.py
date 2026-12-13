"""
ExamWarriors Telegram-Only Video Post Bot
Source: Telegram Bot messages -> Gemini -> Blogger Post
Run by GitHub Actions every 5 minutes.
"""
import os, json, requests

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
BLOG_ID = os.environ.get("BLOG_ID", "")

G_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "")
G_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "")
G_REFRESH_TOKEN = os.environ.get("GOOGLE_REFRESH_TOKEN", "")
BLOGGER_ACCESS_TOKEN = os.environ.get("BLOGGER_ACCESS_TOKEN", "")

STATE_FILE = "state.json"

GEMINI_PROMPT = """
Tumi ExamWarriors blog er jonno post banabe.
Ami je raw information dichhi, seta theke kono tothyo baad debe na, kono notun tothyo add korbe na.
Output sudhu JSON hobe, ei format e:
{
  "title": "13 December Current Affairs | WBCS PSC SSC Rail | ExamWarriors",
  "search_description": "150 character er modhye choto Bengali + English description",
  "labels": ["Current Affairs", "Daily Update"],
  "html": "Puro Blogger HTML,  tag e alt text soho"
}
Title format: [Tarikh] [Topic] | WBCS PSC SSC Rail | ExamWarriors
HTML te heading, card, bold text thakbe, mobile-friendly hobe.
Image alt format: [Tarikh] [Topic] ExamWarriors poster
"""


def safe_err(e):
    """Log e URL/token leak na hoy, tai shudhu error type + status dekhai."""
    resp = getattr(e, "response", None)
    code = f" HTTP {resp.status_code}" if resp is not None else ""
    return f"{type(e).__name__}{code}"


# ---------- STATE ----------
def load_state():
    try:
        with open(STATE_FILE) as f:
            state = json.load(f)
    except Exception:
        state = {}
    state.setdefault("last_update_id", 0)
    state.setdefault("posted_titles", [])
    return state


def save_state(state):
    state["posted_titles"] = state["posted_titles"][-200:]
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, ensure_ascii=False)


# ---------- GEMINI ----------
def process_with_gemini(raw_text):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    headers = {"x-goog-api-key": GEMINI_KEY}
    payload = {
        "contents": [{"parts": [{"text": GEMINI_PROMPT + "\n\nRAW INFO:\n" + raw_text}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    r = requests.post(url, headers=headers, json=payload, timeout=90)
    r.raise_for_status()
    text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
    text = text.replace("```json", "").replace("```", "").strip()
    data = json.loads(text)
    if not data.get("title") or not data.get("html"):
        raise ValueError("Gemini output e title/html nei")
    return data


# ---------- BLOGGER ----------
def get_blogger_token():
    if G_CLIENT_ID and G_CLIENT_SECRET and G_REFRESH_TOKEN:
        r = requests.post(
            "https://oauth2.googleapis.com/token",
            data={
                "client_id": G_CLIENT_ID,
                "client_secret": G_CLIENT_SECRET,
                "refresh_token": G_REFRESH_TOKEN,
                "grant_type": "refresh_token",
            },
            timeout=30,
        )
        r.raise_for_status()
        return r.json()["access_token"]
    return BLOGGER_ACCESS_TOKEN


def post_to_blogger(data, token):
    url = f"https://www.googleapis.com/blogger/v3/blogs/{BLOG_ID}/posts/"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {
        "title": data["title"],
        "labels": data.get("labels", ["Current Affairs"]),
        "content": data["html"],
    }
    r = requests.post(url, headers=headers, json=payload, timeout=60)
    r.raise_for_status()
    print("Blogger Posted:", r.json().get("url"))
    return r.json()


# ---------- TELEGRAM ----------
def get_telegram_updates(state):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates"
    r = requests.get(url, params={"offset": state["last_update_id"] + 1, "timeout": 10}, timeout=30)
    r.raise_for_status()
    return r.json().get("result", [])


def run_telegram(token):
    if not TELEGRAM_TOKEN:
        return
    state = load_state()
    for u in get_telegram_updates(state):
        msg = u.get("message") or u.get("channel_post") or {}
        text = (msg.get("text") or "").strip()
        video = msg.get("video") or {}
        video_file_id = video.get("file_id", "")
        caption = (msg.get("caption") or "").strip()

        # Telegram theke video ba text paowa gele post kore
        if video_file_id or (text and not text.startswith("/")):
            raw_text = caption or text or "Video post"
            data = process_with_gemini(raw_text)
            if data["title"] in state["posted_titles"]:
                print("Skip duplicate:", data["title"])
            else:
                post_to_blogger(data, token)
                state["posted_titles"].append(data["title"])
        # Post successful hole tobei offset age barbe, fail hole next run e abar try hobe
        state["last_update_id"] = u["update_id"]
        save_state(state)


# ---------- MAIN ----------
def main():
    try:
        token = get_blogger_token()
    except Exception as e:
        print("Blogger token error:", safe_err(e))
        return
    try:
        run_telegram(token)
    except Exception as e:
        print("Telegram error:", safe_err(e))


if __name__ == "__main__":
    main()