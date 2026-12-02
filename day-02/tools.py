from agents import function_tool
from ddgs import DDGS
import json
from threading import Lock
import trafilatura
from urllib.parse import urlparse
import requests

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

    
MAX_PAGE_CHARS = 20000


@function_tool
def read_webpage(url: str) -> str:
    """Read the main text content of a public webpage.
    Use this after web search to investigate a source
    in greater detail."""

    print(f"[READ WEBPAGE] {url}")

    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return "Error: Only HTTP and HTTPS URLs are allowed."

        html = trafilatura.fetch_url(url)

        if not html:
            print(f"[READ FAILED] Download failed: {url}")
            return "Error: Unable to download webpage."

        if not content:
            print(f"[READ FAILED] Extraction failed: {url}")
            return "Error: Unable to extract webpage content."

        print(
            f"[READ SUCCESS] "
            f"{len(content):,} characters extracted"
        )

        return json.dumps({
            "url": url,
            "content": content[:MAX_PAGE_CHARS],
            "original_length": len(content),
            "truncated": len(content) > MAX_PAGE_CHARS
        }, ensure_ascii=False)

    except Exception as error:
        return f"Webpage retrieval failed: {error}"


    
@function_tool
def read_webpage(url: str) -> str:
    """Read the main text content of a public webpage.
    Returns extracted content or detailed error information."""

    print(f"[READ WEBPAGE] {url}")

    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return json.dumps({
                "success": False,
                "url": url,
                "error": "Invalid URL scheme"
            })

        response = requests.get(url, timeout=15)

        if response.status_code != 200:
            print(f"[READ FAILED] HTTP {response.status_code}")

            return json.dumps({
                "success": False,
                "url": url,
                "status_code": response.status_code,
                "error": "Webpage access failed",
                "suggestion": "Find an alternative source."
            })

        content = trafilatura.extract(response.text)

        if not content:
            print("[READ FAILED] Extraction failed")

            return json.dumps({
                "success": False,
                "url": url,
                "error": "Unable to extract content"
            })

        print(
            f"[READ SUCCESS] "
            f"{len(content):,} characters extracted"
        )

        return json.dumps({
            "success": True,
            "url": response.url,
            "status_code": response.status_code,
            "content": content[:MAX_PAGE_CHARS],
            "original_length": len(content),
            "truncated": len(content) > MAX_PAGE_CHARS
        }, ensure_ascii=False)

    except Exception as error:
        print(f"[READ FAILED] {error}")

        return json.dumps({
            "success": False,
            "url": url,
            "error": str(error)
        })


