import time
import numpy as np
import pyaudio

# Audio settings
RATE = 44100
CHUNK = 1024
THRESHOLD = 4500       # Kam karo agar clap miss ho, badhao agar false trigger ho
DOUBLE_CLAP_MIN = 0.15 # Seconds between 1st & 2nd clap
DOUBLE_CLAP_MAX = 0.75


def start_double_clap_listener(on_clap, on_level=None, cooldown: float = 2.0):
    """
    Background thread ke liye continuous double-clap listener.
    Double clap detect hone par on_clap() call karta hai aur sunna jaari rakhta hai.
    """
    p = pyaudio.PyAudio()
    stream = p.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=RATE,
        input=True,
        frames_per_buffer=CHUNK,
    )

    last_clap_time = 0.0
    last_trigger_time = 0.0
    print("[Clap Detector]: Active — double clap to wake!")

    try:
        while True:
            raw = stream.read(CHUNK, exception_on_overflow=False)
            data = np.frombuffer(raw, dtype=np.int16)
            peak = int(np.max(np.abs(data)))

            if on_level:
                level = min(peak / 8000.0, 1.0)
                on_level(level, data)

            now = time.time()
            if peak > THRESHOLD and (now - last_trigger_time) > cooldown:
                if DOUBLE_CLAP_MIN < (now - last_clap_time) < DOUBLE_CLAP_MAX:
                    print(f"[Double Clap Detected!]: peak={peak}")
                    last_trigger_time = now
                    last_clap_time = 0.0
                    on_clap()
                else:
                    last_clap_time = now
                    time.sleep(0.08)
    except Exception as e:
        print(f"[Clap Detector Error]: {e}")
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()