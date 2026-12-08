
from tools import SOURCE_CACHE
from schemas import ResearchFindings


def normalize_text(text: str) -> str:
    """Normalize whitespace for text comparison."""
    return " ".join(text.split())


def normalize_quote(quote: str) -> str:
    """Remove surrounding quotation marks."""

    quote = normalize_text(quote)

    pairs = [
        ('"', '"'),
        ("'", "'"),
        ("“", "”"),
        ("‘", "’")
    ]

    for opening, closing in pairs:
        if (
            len(quote) >= 2
            and quote.startswith(opening)
            and quote.endswith(closing)
        ):
            quote = quote[1:-1].strip()
            break

    return quote


def verify_quote(url: str, quote: str) -> bool:
    """Check whether a quotation exists in cached source text."""

    if url not in SOURCE_CACHE:
        return False

    source_content = SOURCE_CACHE[url]["content"]

    normalized_source = normalize_text(source_content)
    normalized_quote = normalize_quote(quote)

    if not normalized_quote:
        return False

    return normalized_quote in normalized_source


def evaluate_evidence(
    findings: ResearchFindings,
    min_credibility: int = 4,
    min_relevance: int = 4
) -> dict:

    accepted = []
    rejected = []
    verified_count = 0

    for evidence in findings.evidence:
        reasons = []

        quote_verified = verify_quote(
            evidence.source_url,
            evidence.supporting_quote
        )

        if quote_verified:
            verified_count += 1

        if evidence.credibility_score < min_credibility:
            reasons.append("Insufficient credibility")

        if evidence.relevance_score < min_relevance:
            reasons.append("Insufficient relevance")

        if not quote_verified:
            if evidence.source_url not in SOURCE_CACHE:
                reasons.append("Source not found in cache")
            else:
                reasons.append("Quotation not found in source")

        if reasons:
            rejected.append({
                "evidence": evidence,
                "reasons": reasons
            })
        else:
            accepted.append(evidence)

    return {
        "accepted": accepted,
        "rejected": rejected,
        "verified_count": verified_count,
        "total_evidence": len(findings.evidence)
    }




