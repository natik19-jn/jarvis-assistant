from pathlib import Path

DOWNLOADS_DIR = Path.home() / "Downloads"

# Temp/incomplete aur system files jo touch nahi karni hain
IGNORED_EXTENSIONS = {".tmp", ".crdownload", ".part", ".ini"}
IGNORED_FILES = {"desktop.ini", "thumbs.db"}

# File categories mapping
FILE_CATEGORIES = {
    "Documents": {".pdf", ".docx", ".doc", ".txt", ".pptx", ".xlsx", ".csv"},
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".webm"},
    "Audio": {".mp3", ".wav", ".m4a"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Installers": {".exe", ".msi"},
    "Code": {".py", ".ipynb", ".cpp", ".c", ".java", ".js", ".html", ".css", ".json", ".sql"},
}