import threading
from core.clap_detector import start_double_clap_listener
from datetime import datetime
from ui.hud import JarvisHUD
from core.wake_word import wait_for_wake_word
from core.listener import listen
from core.speaker import speak
from core.brain import think
from tools.file_organizer import organize_folder, undo_last_organize
from tools.file_search import search_and_summarize
from tools.system_control import (
    open_app,
    take_screenshot,
    get_system_status,
    play_on_youtube,
    search_google,
    control_media,
)


def get_greeting() -> str:
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return "Good morning sir. All systems are online and ready."
    elif 12 <= hour < 17:
        return "Good afternoon sir. All systems are online and ready."
    else:
        return "Good evening sir. All systems are online and ready."


def jarvis_loop(hud: JarvisHUD):
    def say(text: str):
        # Answer hamesha HUD par dikhega
        hud.set_status(text, "#22c55e")
        # Agar VOICE: ON hai tabhi bolega
        if hud.voice_enabled:
            speak(text)

    # Boot greeting (start hote hi bolega)
    hud.set_status("ONLINE — BOOTING", "#22c55e")
    say(get_greeting())
    threading.Thread(
        target=start_double_clap_listener,
        args=(hud.manual_wake_event.set,),
        daemon=True,
    ).start()
    while True:
        # 1. Standby mode — Wake word ("jarvis", "jervis", "laadle") YA center circle tap
        woke_up = wait_for_wake_word(
            on_status=hud.set_status,
            manual_event=hud.manual_wake_event,
        )
        if not woke_up:
            continue

        # 2. Wake up & greet
        say("Yes sir, I am listening.")

        # 3. Listen for user command
        hud.set_status("LISTENING...", "#38bdf8")
        command = listen()
        if not command:
            say("Kuch sunai nahi diya, dubara try karo.")
            continue

        # 4. Instant exit check
        if any(word in command.lower() for word in ("exit", "quit", "bye", "sleep")):
            say("Going to standby mode. Bye sir!")
            break

        # 5. Think with Gemini Brain
        hud.set_status("THINKING...", "#a855f7")
        result = think(command)
        action = result["action"]
        reply = result["reply"]

        # 6. Speak reply & execute tool
        say(reply)

        if action == "exit":
            break
        elif action == "clean":
            hud.set_status("ORGANIZING DOWNLOADS...", "#f59e0b")
            organize_folder()
        elif action == "undo":
            hud.set_status("UNDOING CHANGES...", "#f59e0b")
            undo_last_organize()
        elif action == "search":
            query = result.get("query", "")
            if query:
                hud.set_status("SEARCHING FILES...", "#38bdf8")
                summary = search_and_summarize(query)
                say(summary)
            else:
                say("Kaunsi file dhoondhni hai? Naam clearly batao.")
        elif action == "open_app":
            hud.set_status("OPENING APP...", "#38bdf8")
            msg = open_app(result.get("query", ""))
            say(msg)
        elif action == "screenshot":
            hud.set_status("TAKING SCREENSHOT...", "#38bdf8")
            msg = take_screenshot()
            say(msg)
        elif action == "status":
            hud.set_status("CHECKING SYSTEM STATUS...", "#38bdf8")
            msg = get_system_status()
            say(msg)
        elif action == "play_yt":
            hud.set_status("PLAYING ON YOUTUBE...", "#ef4444")
            msg = play_on_youtube(result.get("query", ""))
            say(msg)
        elif action == "google_search":
            hud.set_status("SEARCHING GOOGLE...", "#38bdf8")
            msg = search_google(result.get("query", ""))
            say(msg)
        elif action == "media":
            hud.set_status("MEDIA CONTROL...", "#a855f7")
            msg = control_media(result.get("query", ""))
            say(msg)


def main():
    hud = JarvisHUD()
    hud.run_in_thread(lambda: jarvis_loop(hud))


if __name__ == "__main__":
    main()