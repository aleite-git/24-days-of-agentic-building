
from tools import SOURCE_CACHE


def normalize_text(text: str) -> str:
    """Normalize whitespace for text comparison."""
    return " ".join(text.split())


def verify_quote(url: str, quote: str) -> bool:
    """Check whether a quotation exists in cached source text."""

    if url not in SOURCE_CACHE:
        return False

    source_content = SOURCE_CACHE[url]["content"]

    normalized_source = normalize_text(source_content)
    normalized_quote = normalize_text(quote)

    if not normalized_quote:
        return False

    return normalized_quote in normalized_source
