import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"


def think(user_command: str) -> dict:
    """
    User command ko Gemini se analyze karwata hai aur action + reply return karta hai.
    """
    prompt = f"""
You are JARVIS, a helpful personal AI assistant on a Windows laptop.
Analyze the user's command and respond ONLY in this exact format:
ACTION: <clean | undo | search | open_app | screenshot | status | play_yt | google_search | media | exit | chat>
QUERY: <keyword / app name if needed, else none>
REPLY: <short, natural, 1-2 line response in the user's language (English or Hinglish)>

Rules:
- If user wants to organize/clean/sort Downloads folder -> ACTION: clean
- If user wants to undo/revert last folder organization -> ACTION: undo
- If user wants to find, search, or summarize a local file -> ACTION: search and put the main filename keyword in QUERY
- If user wants to open an app or website (chrome, brave, vscode, notepad, calculator, youtube, github, etc.) -> ACTION: open_app and put the app/site name in QUERY
- If user wants to take a screenshot -> ACTION: screenshot
- If user wants battery, CPU, RAM, or system status -> ACTION: status
- If user wants to play a song/video on YouTube -> ACTION: play_yt and put the song/video name in QUERY
- If user wants to search something on Google/web -> ACTION: google_search and put the search query in QUERY
- If user wants to change volume (up/down/mute) or pause/play/next media -> ACTION: media and put the keyword (up/down/mute/pause/play/next) in QUERY
- If user wants to close/quit/exit/bye -> ACTION: exit
- For any general question, greeting, or chat -> ACTION: chat

User command: "{user_command}"
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        text = response.text.strip()

        action = "chat"
        query = ""
        reply = text

        for line in text.splitlines():
            if line.startswith("ACTION:"):
                action = line.replace("ACTION:", "").strip().lower()
            elif line.startswith("QUERY:"):
                q = line.replace("QUERY:", "").strip()
                query = "" if q.lower() == "none" else q
            elif line.startswith("REPLY:"):
                reply = line.replace("REPLY:", "").strip()

        return {"action": action, "query": query, "reply": reply}
    except Exception as e:
        return {"action": "chat", "query": "", "reply": f"AI brain mein error aaya: {e}"}