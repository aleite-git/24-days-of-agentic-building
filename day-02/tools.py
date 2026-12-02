from agents import function_tool
from ddgs import DDGS
import json
from threading import Lock


@function_tool
def xyz123(a: float, b: float) -> float:
    """calculates the profit given revenue and costs"""

    print(f"[TOOL CALLED] a={a}, b={b}")

    return a - b


from pathlib import Path

NOTES_FILE = Path(__file__).parent / "notes.txt"


@function_tool
def save_note(note: str) -> str:
    """Save a business note for future reference."""

    print(f"[SAVE TOOL CALLED] {note}")

    with NOTES_FILE.open("a", encoding="utf-8") as file:
        file.write(note + "\n")

    return "Note saved successfully."


@function_tool
def read_notes() -> str:
    """Retrieve previously saved business notes."""

    print("[READ TOOL CALLED]")

    if not NOTES_FILE.exists():
        return "No notes have been saved yet."

    return NOTES_FILE.read_text(encoding="utf-8")

MAX_SEARCHES = 5
search_count = 0
search_lock = Lock()

@function_tool
def search_web(query: str) -> str:
    """Search the web for current information.
    Maximum five searches per task."""

    global search_count

    with search_lock:
        if search_count >= MAX_SEARCHES:
            print("[SEARCH BLOCKED] Budget exhausted")
            return (
                "Search budget exhausted. "
                "Complete the task using existing evidence."
            )

        search_count += 1
        current_search = search_count

    print(f"[SEARCH {current_search}/{MAX_SEARCHES}] {query}")

    try:
        results = DDGS().text(
            query,
            max_results=5,
            backend="bing"
        )

        return json.dumps(results, ensure_ascii=False)

    except Exception as error:
        return f"Web search failed: {error}"
