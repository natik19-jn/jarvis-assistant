import shutil
from pathlib import Path
from collections import defaultdict
from config.settings import (
    FILE_CATEGORIES,
    IGNORED_EXTENSIONS,
    IGNORED_FILES,
    DOWNLOADS_DIR,
)
from utils.logger import save_move_history, load_move_history, clear_move_history


def get_category(extension: str) -> str:
    ext = extension.lower()
    for category, extensions in FILE_CATEGORIES.items():
        if ext in extensions:
            return category
    return "Others"


def scan_folder(target_dir: Path) -> dict[str, list[Path]]:
    grouped = defaultdict(list)
    if not target_dir.exists():
        print(f"Folder nahi mila: {target_dir}")
        return grouped

    for item in target_dir.iterdir():
        if (
            item.is_file()
            and item.suffix.lower() not in IGNORED_EXTENSIONS
            and item.name.lower() not in IGNORED_FILES
        ):
            category = get_category(item.suffix)
            grouped[category].append(item)
    return grouped


def show_preview(grouped: dict[str, list[Path]]) -> None:
    print("\n--- JARVIS Preview: Yeh files organize hongi ---")
    total = 0
    for category, files in grouped.items():
        total += len(files)
        sample_names = ", ".join(f.name for f in files[:3])
        extra = f" (+{len(files) - 3} more)" if len(files) > 3 else ""
        print(f"[{category}] ({len(files)} files): {sample_names}{extra}")
    print(f"\nTotal files to move: {total}")


def get_safe_destination(dest_dir: Path, filename: str) -> Path:
    dest_path = dest_dir / filename
    counter = 1
    while dest_path.exists():
        stem = Path(filename).stem
        suffix = Path(filename).suffix
        dest_path = dest_dir / f"{stem}_{counter}{suffix}"
        counter += 1
    return dest_path


def organize_folder(target_path: Path | None = None) -> None:
    folder = Path(target_path) if target_path else DOWNLOADS_DIR
    grouped = scan_folder(folder)

    if not grouped:
        print(f"\n'{folder.name}' folder already clean hai!")
        return

    show_preview(grouped)
    confirm = input("\nKya main in files ko move kar doon? (y/n): ").strip().lower()

    if confirm != "y":
        print("Operation cancelled. Koi file move nahi ki gayi.")
        return

    moved_records = []
    for category, files in grouped.items():
        category_dir = folder / category
        category_dir.mkdir(exist_ok=True)
        for file_path in files:
            safe_dest = get_safe_destination(category_dir, file_path.name)
            shutil.move(str(file_path), str(safe_dest))
            moved_records.append({"from": str(file_path), "to": str(safe_dest)})

    save_move_history(moved_records)
    print(f"\nDone! {len(moved_records)} files safely organize ho gayi hain.")
    print("Galti se ho gaya ho toh 'undo' type karke wapas la sakte ho.")


def undo_last_organize() -> None:
    history = load_move_history()
    if not history:
        print("\nUndo karne ke liye koi recent action nahi mila.")
        return

    restored_count = 0
    parent_dirs = set()

    for record in reversed(history):
        src = Path(record["to"])
        dest = Path(record["from"])
        if src.exists():
            shutil.move(str(src), str(dest))
            parent_dirs.add(src.parent)
            restored_count += 1

    # Khaali category folders hata do
    for d in parent_dirs:
        try:
            if d.exists() and not any(d.iterdir()):
                d.rmdir()
        except OSError:
            pass

    clear_move_history()
    print(f"\nUndo complete! {restored_count} files wapas apni jagah aa gayi hain.")