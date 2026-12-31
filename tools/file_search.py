from pathlib import Path
from pypdf import PdfReader
from core.brain import client

SEARCH_DIRS = [
    Path.home() / "Downloads",
    Path.home() / "Documents",
]

TEXT_EXTENSIONS = {".txt", ".md", ".py", ".csv", ".json"}


def find_files(keyword: str, max_results: int = 5) -> list[Path]:
    """Filename ke hisaab se Downloads aur Documents mein files dhoondhta hai."""
    matches = []
    kw = keyword.lower().strip()

    for base_dir in SEARCH_DIRS:
        if not base_dir.exists():
            continue
        for item in base_dir.rglob("*"):
            if item.is_file() and kw in item.name.lower():
                matches.append(item)
                if len(matches) >= max_results:
                    return matches
    return matches


def extract_text(file_path: Path, max_chars: int = 6000) -> str:
    """PDF ya text file se text extract karta hai."""
    ext = file_path.suffix.lower()

    if ext == ".pdf":
        reader = PdfReader(str(file_path))
        chunks = []
        for page in reader.pages[:5]:
            text = page.extract_text() or ""
            chunks.append(text)
        return "\n".join(chunks)[:max_chars]

    if ext in TEXT_EXTENSIONS:
        return file_path.read_text(encoding="utf-8", errors="ignore")[:max_chars]

    return ""


def search_and_summarize(keyword: str) -> str:
    """File dhoondh kar preview dikhata hai aur user choose kare toh summarize karta hai."""
    matches = find_files(keyword)
    if not matches:
        return f"'{keyword}' naam se koi file Downloads ya Documents mein nahi mili."

    print("\n--- Mili hui files ---")
    for idx, f in enumerate(matches, start=1):
        print(f"{idx}. {f.name}  ({f.parent})")

    choice = input("\nKis number ki file summarize karni hai? (Enter dabao skip karne ke liye): ").strip()
    if not choice.isdigit():
        return "Theek hai, summarize skip kar diya."

    index = int(choice) - 1
    if not (0 <= index < len(matches)):
        return "Galat number choose kiya."

    target_file = matches[index]
    content = extract_text(target_file)
    if not content.strip():
        return f"'{target_file.name}' se text nahi nikal paya (maybe scanned PDF ya unsupported format)."

    if not client:
        return "GEMINI_API_KEY nahi mili, summarize nahi kar sakta."

    prompt = (
        f"Summarize the following file '{target_file.name}' in 4-5 crisp bullet points "
        f"in simple Hinglish:\n\n{content}"
    )
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return response.text.strip()