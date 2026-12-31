import json
from pathlib import Path

HISTORY_FILE = Path("move_history.json")


def save_move_history(moves: list[dict[str, str]]) -> None:
    """Last organize operation ki file paths save karta hai."""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(moves, f, indent=2)


def load_move_history() -> list[dict[str, str]]:
    """Saved history load karta hai."""
    if not HISTORY_FILE.exists():
        return []
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def clear_move_history() -> None:
    """Undo hone ke baad history file delete kar deta hai."""
    if HISTORY_FILE.exists():
        HISTORY_FILE.unlink()