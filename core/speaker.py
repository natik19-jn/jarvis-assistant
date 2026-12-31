import threading
import pyttsx3

_lock = threading.Lock()


def speak(text: str):
    if not text:
        return
    print(f"[JARVIS]: {text}")
    with _lock:
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 175)
            engine.setProperty("volume", 1.0)
            engine.say(text)
            engine.runAndWait()
            engine.stop()
        except Exception as e:
            print(f"[Speaker Error]: {e}")