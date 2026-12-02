
import json
import requests
import trafilatura

from pathlib import Path
from threading import Lock
from urllib.parse import urlparse
from agents import function_tool
from ddgs import DDGS


# -------------------------
# CONFIGURATION
# -------------------------

NOTES_FILE = Path(__file__).parent / "notes.txt"

MAX_PAGE_CHARS = 20000

SOURCE_CACHE = {}

MAX_SEARCHES = 3
MAX_READS = 5

search_count = 0
read_count = 0
cache_hits = 0

budget_lock = Lock()


# -------------------------
# BUDGET MANAGEMENT
# -------------------------

def reset_research_budget(
    max_searches: int = 3,
    max_reads: int = 5
):
    global MAX_SEARCHES, MAX_READS
    global search_count, read_count, cache_hits

    if max_searches < 0 or max_reads < 0:
        raise ValueError("Budgets cannot be negative.")

    with budget_lock:
        MAX_SEARCHES = max_searches
        MAX_READS = max_reads

        search_count = 0
        read_count = 0
        cache_hits = 0

    print(
        f"[BUDGET RESET] "
        f"Searches: {max_searches}, "
        f"Reads: {max_reads}"
    )


def get_research_budget():
    with budget_lock:
        return {
            "searches_used": search_count,
            "searches_remaining": MAX_SEARCHES - search_count,
            "reads_used": read_count,
            "reads_remaining": MAX_READS - read_count,
            "cache_hits": cache_hits
        }


# -------------------------
# CALCULATOR
# -------------------------

@function_tool
def xyz123(a: float, b: float) -> float:
    """Calculates profit given revenue and costs."""

    print(f"[TOOL CALLED] a={a}, b={b}")

    return a - b


# -------------------------
# NOTES
# -------------------------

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


# -------------------------
# WEB SEARCH
# -------------------------

@function_tool
def search_web(query: str) -> str:
    """Search the web for current information.
    Subject to the application's research budget."""

    global search_count

    with budget_lock:
        if search_count >= MAX_SEARCHES:
            print("[SEARCH BLOCKED] Budget exhausted")

            return (
                "Search budget exhausted. "
                "Use existing evidence."
            )

        search_count += 1
        current_search = search_count

    print(
        f"[SEARCH {current_search}/{MAX_SEARCHES}] "
        f"{query}"
    )

    try:
        results = DDGS().text(
            query,
            max_results=5,
            backend="bing"
        )

        return json.dumps(
            results,
            ensure_ascii=False
        )

    except Exception as error:
        return f"Web search failed: {error}"


# -------------------------
# WEBPAGE RETRIEVAL
# -------------------------

@function_tool
def read_webpage(url: str) -> str:
    """Read the main text content of a public webpage.
    Cached pages can be reused without consuming
    the webpage download budget."""

    global read_count, cache_hits

    print(f"[READ WEBPAGE] {url}")

    try:
        parsed = urlparse(url)

        if (
            parsed.scheme not in ("http", "https")
            or not parsed.hostname
        ):
            return json.dumps({
                "success": False,
                "url": url,
                "error": "Invalid URL"
            })

        # Check cache and download budget
        with budget_lock:

            if url in SOURCE_CACHE:
                cache_hits += 1

                print(f"[CACHE HIT] {url}")

                return json.dumps(
                    SOURCE_CACHE[url],
                    ensure_ascii=False
                )

            if read_count >= MAX_READS:
                print("[READ BLOCKED] Budget exhausted")

                return json.dumps({
                    "success": False,
                    "url": url,
                    "error": "Webpage budget exhausted",
                    "suggestion": "Use existing evidence."
                })

            read_count += 1
            current_read = read_count

        print(
            f"[READ {current_read}/{MAX_READS}] "
            f"{url}"
        )

        # Download webpage
        response = requests.get(url, timeout=15)

        if response.status_code != 200:
            print(
                f"[READ FAILED] HTTP "
                f"{response.status_code}"
            )

            return json.dumps({
                "success": False,
                "url": url,
                "status_code": response.status_code,
                "error": "Webpage access failed",
                "suggestion": "Find an alternative source."
            })

        # Extract text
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

        # Prepare response
        page_data = {
            "success": True,
            "url": response.url,
            "status_code": response.status_code,
            "content": content[:MAX_PAGE_CHARS],
            "original_length": len(content),
            "truncated": len(content) > MAX_PAGE_CHARS
        }

        # Store source
        with budget_lock:
            SOURCE_CACHE[url] = page_data
            SOURCE_CACHE[response.url] = page_data

        print(f"[CACHE STORED] {response.url}")

        return json.dumps(
            page_data,
            ensure_ascii=False
        )

    except Exception as error:
        print(f"[READ FAILED] {error}")

        return json.dumps({
            "success": False,
            "url": url,
            "error": str(error)
        })
