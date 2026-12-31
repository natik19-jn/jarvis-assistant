import time
import numpy as np
import pyaudio

# Audio settings
RATE = 44100
CHUNK = 1024
THRESHOLD = 4500       # Clap sensitivity (kam karo agar clap miss ho, badhao agar false trigger ho)
DOUBLE_CLAP_MIN = 0.15 # Seconds between 1st & 2nd clap
DOUBLE_CLAP_MAX = 0.75


def wait_for_double_clap(on_level=None) -> bool:
    """
    Microphone se live audio sunta hai.
    on_level: optional callback(level_float_0_to_1) jo HUD ke frequency visualizer ko animate karega.
    Double clap detect hone par True return karta hai.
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
    try:
        while True:
            raw = stream.read(CHUNK, exception_on_overflow=False)
            data = np.frombuffer(raw, dtype=np.int16)
            peak = int(np.max(np.abs(data)))

            # Visualizer ke liye normalized level (0.0 to 1.0)
            if on_level:
                level = min(peak / 8000.0, 1.0)
                on_level(level, data)

            now = time.time()
            if peak > THRESHOLD:
                if DOUBLE_CLAP_MIN < (now - last_clap_time) < DOUBLE_CLAP_MAX:
                    return True
                last_clap_time = now
                time.sleep(0.08)  # Single clap echo avoid karne ke liye
    except KeyboardInterrupt:
        return False
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()