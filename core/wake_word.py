import speech_recognition as sr

WAKE_WORDS = (
    "hey jarvis",
    "jarvis wake up",
    "jarvis",
    "jervis",
    "service",
    "laadle",
    "ladle",
    "aegis",
    "hey aegis",
    "baby aegis",
    "wake up",
    "suno jarvis",
)


def wait_for_wake_word(on_status=None, manual_event=None) -> bool:
    """
    Wake word bolne YA center STANDBY button tap karne par True return karta hai.
    """
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True

    with sr.Microphone() as source:
        if on_status:
            on_status("STANDBY — SAY 'JARVIS' OR TAP CORE", "#00f0ff")
        recognizer.adjust_for_ambient_noise(source, duration=0.4)

        while True:
            if manual_event and manual_event.is_set():
                manual_event.clear()
                return True

            try:
                audio = recognizer.listen(source, timeout=1.5, phrase_time_limit=4)
                if manual_event and manual_event.is_set():
                    manual_event.clear()
                    return True

                text = recognizer.recognize_google(audio, language="en-IN").lower().strip()
                print(f"[Standby heard]: {text}")

                if any(word in text for word in WAKE_WORDS):
                    return True

            except sr.WaitTimeoutError:
                continue
            except sr.UnknownValueError:
                continue
            except sr.RequestError as e:
                print(f"[Wake Word API error]: {e}")
                continue
            except Exception as e:
                print(f"[Wake Word error]: {e}")
                continue