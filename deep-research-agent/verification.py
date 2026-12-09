from schemas import Evidence

def normalise_text(text: str) -> str:
    """
    Normalizes text by removing extra whitespace and newlines.
    """
    return ' '.join(text.split())

def verify_evidence(
        evidence: Evidence,
        source_cache: dict[str,str]
) -> bool:
    """
    Verifies the evidence against the source cache.
    """

    if evidence.source_url not in source_cache:
        return False

    source = source_cache[evidence.source_url]

    normalised_source = normalise_text(source)
    normalised_quote = normalise_text(
        evidence.supporting_quote
    )

    if not normalised_quote:
        return False

    return normalised_quote in normalised_source