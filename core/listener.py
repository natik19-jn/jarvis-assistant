import speech_recognition as sr


def listen(timeout: int = 8, phrase_time_limit: int = 10) -> str:
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 400
    recognizer.dynamic_energy_threshold = False
    recognizer.pause_threshold = 1.0  # Bolte waqt pause lene par cut nahi karega

    with sr.Microphone() as source:
        print("[Listener]: Listening for command...")
        recognizer.adjust_for_ambient_noise(source, duration=0.6)

        try:
            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit,
            )
            print("[Listener]: Recognizing...")
            text = recognizer.recognize_google(audio, language="en-IN").strip()
            print(f"[Command heard]: {text}")
            return text

        except sr.WaitTimeoutError:
            print("[Listener]: Timeout — koi aawaz start nahi hui.")
            return ""
        except sr.UnknownValueError:
            print("[Listener]: Audio mila, par words samajh nahi aaye.")
            return ""
        except sr.RequestError as e:
            print(f"[Listener API Error]: Internet/Google SR issue — {e}")
            return ""
        except Exception as e:
            print(f"[Listener Error]: {e}")
            return ""