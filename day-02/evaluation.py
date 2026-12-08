
from schemas import Evidence, ResearchFindings
from tools import SOURCE_CACHE



MIN_EVIDENCE = 3
MIN_SOURCES = 2
MIN_VERIFICATION_RATE = 0.8


def evaluate_research(
    findings: ResearchFindings,
    accepted_evidence: list[Evidence],
    verified_count: int
) -> dict:

    unique_sources = {
        SOURCE_CACHE.get(e.source_url, {}).get(
            "url", e.source_url
        )
        for e in accepted_evidence
    }

    total_evidence = len(findings.evidence)

    verification_rate = (
        verified_count / total_evidence
        if total_evidence else 0.0
    )

    issues = []

    if len(accepted_evidence) < MIN_EVIDENCE:
        issues.append("Insufficient accepted evidence")

    if len(unique_sources) < MIN_SOURCES:
        issues.append("Insufficient source diversity")

    if verification_rate < MIN_VERIFICATION_RATE:
        issues.append("Low quotation verification rate")

    if findings.confidence == "low":
        issues.append("Low model confidence")

    return {
        "sufficient": len(issues) == 0,
        "accepted_evidence": len(accepted_evidence),
        "unique_sources": len(unique_sources),
        "verification_rate": verification_rate,
        "confidence": findings.confidence,
        "issues": issues,
        "knowledge_gaps": findings.knowledge_gaps
    }
