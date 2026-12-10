from ddgs import DDGS
import requests
import trafilatura
from budget import ResearchBudget

SOURCE_CACHE = {}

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

def read_webpage(url: str, budget: ResearchBudget):

    if url in SOURCE_CACHE:
        print(f"[CACHE HIT] {url}")
        return SOURCE_CACHE[url]

    print(f"[CACHE MISS] {url}")

    if not budget.consume_download():
        print("[BUDGET] Page download limit reached.") 
        return "Webpage retrieval blocked: download budget exhausted."


    
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()

        content = trafilatura.extract(response.text)

        if not content:
            return "Unable to extract webpage content."

        SOURCE_CACHE[url] = content
        
        print(f"[CACHE STORED] {url}")

        return content

    except Exception as error:
        return f"[WEBPAGE READ FAILED] {error}"

    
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
