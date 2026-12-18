from ddgs import DDGS
import requests
import trafilatura
from budget import ResearchBudget
import os
from schemas import RetrievalResult

SOURCE_CACHE = {}
USER_AGENT = "DeepResearchAgent/0.1"

def search_web(query: str, budget: ResearchBudget):

    if not budget.consume_search():
        print("[BUDGET] Search limit reached.")
        return []
    
    try:
        results = DDGS().text(
            query,
            max_results=5,
            backend="yahoo"
        )
    except Exception as error:
        print(f"[SEARCH FAILED] {error}")
        return []
    
    return results

SEARCH_TOOL = {
    "type": "function",
    "name": "search_web",
    "description": (
        "Search the web for information relevant "
        "to a research question."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The web search query."
            }
        },
        "required": ["query"],
        "additionalProperties": False
    },
    "strict": True
}

def read_webpage(
    url: str,
    budget: ResearchBudget
) -> RetrievalResult:

    if url in SOURCE_CACHE:
        print(f"[CACHE HIT] {url}")

        return RetrievalResult(
            success=True,
            url=url,
            content=SOURCE_CACHE[url]
        )

    if not budget.consume_download():
        print("[BUDGET] Page download limit reached.")

        return RetrievalResult(
            success=False,
            url=url,
            error="Download budget exhausted."
        )

    print(f"[CACHE MISS] {url}")

    try:
        contact_email = os.environ["RESEARCH_CONTACT_EMAIL"]

        headers = {
            "User-Agent": (
                f"{USER_AGENT} (contact: {contact_email})"
            )
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        content = trafilatura.extract(response.text)

        if not content:
            print(f"[EXTRACTION FAILED] {url}")

            return RetrievalResult(
                success=False,
                url=url,
                error="Unable to extract webpage content."
            )

        SOURCE_CACHE[url] = content

        print(f"[CACHE STORED] {url}")

        return RetrievalResult(
            success=True,
            url=url,
            content=content
        )

    except requests.HTTPError as error:
        status = error.response.status_code

        print(f"[HTTP ERROR] {status} | {url}")

        return RetrievalResult(
            success=False,
            url=url,
            error=f"HTTP {status}"
        )

    except Exception as error:
        print(f"[RETRIEVAL ERROR] {url} | {error}")

        return RetrievalResult(
            success=False,
            url=url,
            error=str(error)
        )

    
READ_TOOL = {

    "type": "function",
    "name": "read_webpage",
    "description": (
        "Read the content of a webpage to obtain"
        "more detailed information than search results provides."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "url": {
                "type": "string",
                "description": "The URL of the webpage to read."
            }
        },
        "required": ["url"],
        "additionalProperties": False
    },
    "strict": True
}
