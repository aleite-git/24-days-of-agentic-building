from ddgs import DDGS



def search_web(query: str):
    try:
        results = DDGS().text(
            query,
            max_results=5,
            backend="bing"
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


