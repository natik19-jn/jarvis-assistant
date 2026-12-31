import datetime
import threading

from core.brain import ask_gemini
from core.listener import listen_command
from core.speaker import speak
from core.wake_word import wait_for_wake_word
from tools.router import execute_action
from ui.hud import JarvisHUD


def get_greeting() -> str:
    hour = datetime.datetime.now().hour
    if 5 <= hour < 12:
        return "Good morning sir. All systems are online and ready."
    if 12 <= hour < 17:
        return "Good afternoon sir. All systems are online and ready."
    return "Good evening sir. All systems are online and ready."


# Actions jinke liye voice se Yes/No confirmation zaroori hai
SENSITIVE_ACTIONS = {
    "organize_downloads",
    "delete_file",
    "shutdown",
    "restart",
}


def jarvis_loop(hud: JarvisHUD):
    def say(text: str):
        # Answer hamesha HUD par dikhega
        hud.set_status(text, "#22c55e")
        # Agar VOICE: ON hai tabhi bolega
        if hud.voice_enabled:
            speak(text)

    def confirm_action(prompt_text: str) -> bool:
        """Destructive/sensitive actions se pehle Yes/No confirmation leta hai."""
        say(f"{prompt_text} Confirm karein — Yes ya No?")
        hud.set_status("AWAITING CONFIRMATION", "#f59e0b")

        reply = listen_command(on_status=hud.set_status)
        if not reply:
            say("Koi jawab nahi mila, action cancel kar diya.")
            return False

        reply_lower = reply.lower()
        if any(w in reply_lower for w in ("yes", "haan", "han", "confirm", "kar do", "proceed")):
            return True

        say("Theek hai sir, action cancel kar diya.")
        return False

    # Boot greeting (start hote hi bolega)
    hud.set_status("ONLINE - BOOTING", "#22c55e")
    say(get_greeting())

    while True:
        try:
            # 1. Standby mode — Wake word ("jarvis", "jervis", etc.) ya Tap Core
            hud.set_status("STANDBY — SAY 'JARVIS' OR TAP CORE", "#00f0ff")
            woke_up = wait_for_wake_word(
                on_status=hud.set_status,
                manual_event=hud.manual_wake_event,
            )
            if not woke_up:
                continue

            # 2. Active Listening — Command suno
            say("Yes sir, I am listening.")
            hud.set_status("LISTENING...", "#38bdf8")
            command = listen_command(on_status=hud.set_status)

            if not command:
                say("Sorry sir, I didn't catch that.")
                continue

            print(f"[Command heard]: {command}")
            hud.set_status("THINKING...", "#a855f7")

            # 3. Gemini Brain se action + response nikalo
            result = ask_gemini(command)

            # Fallback agar ask_gemini plain string return kare
            if isinstance(result, str):
                say(result)
                continue

            if not isinstance(result, dict):
                say("Sorry sir, response samajh nahi aaya.")
                continue

            action = str(result.get("action", "chat")).lower().strip()
            response_text = result.get("response") or result.get("reply") or ""

            # 4A. General conversation (chat)
            if action == "chat":
                say(response_text or "Maaf kijiye sir, iska jawab mere paas nahi hai.")

            # 4B. Exit / Sleep command
            elif action in ("exit", "quit", "bye"):
                say(response_text or "Goodbye sir. Going offline.")
                break

            # 4C. Destructive / Sensitive actions (confirmation required)
            elif action in SENSITIVE_ACTIONS:
                label = action.replace("_", " ")
                if confirm_action(f"Sir, main {label} karne ja raha hoon."):
                    tool_result = execute_action(result)
                    say(tool_result if isinstance(tool_result, str) and tool_result else (response_text or "Ho gaya sir."))

            # 4D. Normal actions (open_app, search, weather, play_youtube, etc.)
            else:
                if response_text:
                    say(response_text)
                tool_result = execute_action(result)
                if isinstance(tool_result, str) and tool_result:
                    say(tool_result)

        except Exception as e:
            print(f"[JARVIS Loop Error]: {e}")
            say("Sir, ek chhota error aa gaya, main wapas standby par ja raha hoon.")


if __name__ == "__main__":
    hud = JarvisHUD()
    worker = threading.Thread(target=jarvis_loop, args=(hud,), daemon=True)
    worker.start()
    hud.run()