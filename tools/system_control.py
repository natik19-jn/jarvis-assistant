import subprocess
import urllib.parse
import webbrowser
from datetime import datetime
from pathlib import Path
import psutil
import pyautogui
import pywhatkit

SCREENSHOT_DIR = Path.home() / "Pictures" / "JARVIS_Screenshots"


def open_app(target: str) -> str:
    """Common Windows apps aur websites safely kholta hai."""
    t = target.lower().strip()

    apps = {
        "notepad": "notepad",
        "calculator": "calc",
        "calc": "calc",
        "explorer": "explorer",
        "files": "explorer",
        "cmd": "cmd",
        "terminal": "wt",
        "vscode": "code",
        "vs code": "code",
        "code": "code",
        "chrome": "chrome",
        "brave": "brave",
    }

    websites = {
        "youtube": "https://www.youtube.com",
        "github": "https://github.com",
        "linkedin": "https://www.linkedin.com",
        "google": "https://www.google.com",
    }

    for key, url in websites.items():
        if key in t:
            webbrowser.open(url)
            return f"{key.capitalize()} khol diya."

    for key, cmd in apps.items():
        if key in t:
            try:
                subprocess.Popen(cmd, shell=True)
                return f"{key.capitalize()} open kar diya."
            except Exception as e:
                return f"{key} open karne mein error aaya: {e}"

    return f"'{target}' meri safe apps list mein nahi mila."


def take_screenshot() -> str:
    """Screenshot lekar timestamp ke saath save karta hai."""
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    save_path = SCREENSHOT_DIR / filename

    img = pyautogui.screenshot()
    img.save(str(save_path))
    return f"Screenshot save ho gaya: {filename}"


def get_system_status() -> str:
    """Battery, CPU, aur RAM status return karta hai."""
    cpu = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory().percent
    battery = psutil.sensors_battery()

    if battery:
        plugged = "charging par hai" if battery.power_plugged else "battery par chal raha hai"
        bat_text = f"Battery {battery.percent}% hai aur laptop {plugged}."
    else:
        bat_text = "Battery info available nahi hai."

    return f"{bat_text} CPU usage {cpu}% aur RAM usage {ram}% hai."


def play_on_youtube(query: str) -> str:
    """YouTube par seedha video ya gaana search karke play karta hai."""
    if not query.strip():
        return "Kaunsa gaana ya video chalana hai?"
    try:
        pywhatkit.playonyt(query)
        return f"YouTube par {query} play kar diya."
    except Exception as e:
        return f"YouTube play error: {e}"


def search_google(query: str) -> str:
    """Default browser mein Google search kholta hai."""
    if not query.strip():
        return "Kya search karna hai?"
    url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
    webbrowser.open(url)
    return f"Google par '{query}' search kar diya."


def control_media(command: str) -> str:
    """Volume aur media (play/pause/mute/next) control karta hai."""
    c = command.lower().strip()

    if "up" in c or "increase" in c or "badha" in c:
        for _ in range(5):
            pyautogui.press("volumeup")
        return "Volume badha diya."
    elif "down" in c or "decrease" in c or "kam" in c:
        for _ in range(5):
            pyautogui.press("volumedown")
        return "Volume kam kar diya."
    elif "mute" in c or "unmute" in c or "chup" in c:
        pyautogui.press("volumemute")
        return "Audio mute/unmute toggle kar diya."
    elif "pause" in c or "play" in c or "stop" in c or "resume" in c:
        pyautogui.press("playpause")
        return "Media play/pause kar diya."
    elif "next" in c or "skip" in c:
        pyautogui.press("nexttrack")
        return "Next track par switch kar diya."
    else:
        return "Media command samajh nahi aayi."