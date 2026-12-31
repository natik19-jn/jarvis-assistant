import time
from core.wake_word import wait_for_wake_word
from core.speaker import speak
from ui.hud import JarvisHUD

hud = JarvisHUD()


def worker():
    detected = wait_for_wake_word(on_status=hud.set_status)
    if detected:
        hud.set_status("YES SIR — JARVIS ONLINE!", "#22c55e")
        speak("Yes sir, I am online. How can I help you?")
        time.sleep(1)


hud.run_in_thread(worker)