
from dataclasses import dataclass
from schemas import Evidence


@dataclass
class EvaluationCriteria:

    min_verified_evidence: int = 3
    min_distinct_sources: int = 2
    min_verification_rate: float = 0.8


@dataclass
class EvaluationResult:

    total_evidence: int
    verified_count: int
    rejected_count: int
    distinct_sources: int
    verification_rate: float | None
    knowledge_gap_count: int
    sufficient: bool
    reasons: list[str]


def evaluate_research(
    verified_evidence: list[Evidence],
    rejected_evidence: list[Evidence],
    knowledge_gaps: list[str],
    criteria: EvaluationCriteria
) -> EvaluationResult:

    verified_count = len(verified_evidence)
    rejected_count = len(rejected_evidence)

    total_evidence = verified_count + rejected_count

    distinct_sources = len({
        evidence.source_url
        for evidence in verified_evidence
    })

    verification_rate = (
        verified_count / total_evidence
        if total_evidence > 0
        else None
    )

    reasons = []

    if verified_count < criteria.min_verified_evidence:
        reasons.append(
            "Insufficient verified evidence."
        )

    if distinct_sources < criteria.min_distinct_sources:
        reasons.append(
            "Insufficient distinct sources."
        )

    if verification_rate is None:
        reasons.append(
            "No evidence available for verification."
        )
    elif verification_rate < criteria.min_verification_rate:
        reasons.append(
            "Verification rate below minimum threshold."
        )

    return EvaluationResult(
        total_evidence=total_evidence,
        verified_count=verified_count,
        rejected_count=rejected_count,
        distinct_sources=distinct_sources,
        verification_rate=verification_rate,
        knowledge_gap_count=len(knowledge_gaps),
        sufficient=len(reasons) == 0,
        reasons=reasons
    )

