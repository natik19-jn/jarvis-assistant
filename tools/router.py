from tools.file_search import search_and_summarize
from tools.system_control import (
    control_media,
    get_system_status,
    open_app,
    play_on_youtube,
    search_google,
    take_screenshot,
)


def execute_action(result: dict) -> str:
    """Gemini ke returned JSON action ko sahi tool function par route karta hai."""
    action = str(result.get("action", "")).lower().strip()
    target = (
        result.get("target")
        or result.get("query")
        or result.get("keyword")
        or result.get("command")
        or result.get("param")
        or ""
    )

    if action == "open_app":
        return open_app(target)
    if action == "take_screenshot":
        return take_screenshot()
    if action == "get_system_status":
        return get_system_status()
    if action == "play_on_youtube":
        return play_on_youtube(target)
    if action == "search_google":
        return search_google(target)
    if action == "control_media":
        return control_media(target)
    if action in ("search_and_summarize", "search_file", "search_files"):
        return search_and_summarize(target)

    return ""
