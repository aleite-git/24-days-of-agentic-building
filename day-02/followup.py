
import json


CORRECTIVE_STRATEGIES = {
    "Insufficient accepted evidence": (
        "Find additional relevant, credible evidence "
        "that directly answers the research question."
    ),

    "Insufficient source diversity": (
        "Prioritise sources from different publishers "
        "and independent institutions. Avoid relying "
        "on the same sources already collected."
    ),

    "Low quotation verification rate": (
        "Extract short, continuous, verbatim quotations. "
        "Preserve the exact wording and punctuation "
        "of the retrieved source."
    ),

    "Low model confidence": (
        "Investigate the unresolved uncertainties. "
        "Seek stronger evidence and independent "
        "corroboration. Do not increase confidence "
        "unless the evidence justifies it."
    )
}


def build_followup_input(
    objective: str,
    result: dict
) -> str:

    evaluation = result["evaluation"]

    accepted_evidence = result["verification"]["accepted"]

    strategies = [
        CORRECTIVE_STRATEGIES.get(
            issue,
            f"Investigate and address: {issue}"
        )
        for issue in evaluation["issues"]
    ]

    existing_evidence = [
        {
            "claim": evidence.claim,
            "source_url": evidence.source_url,
            "limitations": evidence.limitations
        }
        for evidence in accepted_evidence
    ]

    return (
        f"Overall objective:\n{objective}\n\n"

        f"Research question:\n{result['question']}\n\n"

        "This is a targeted follow-up research round.\n"

        "The initial research did not meet "
        "all quality requirements.\n\n"

        "QUALITY ISSUES:\n"
        f"{json.dumps(evaluation['issues'], indent=2)}\n\n"

        "CORRECTIVE STRATEGIES:\n"
        f"{json.dumps(strategies, indent=2)}\n\n"

        "PREVIOUSLY ACCEPTED EVIDENCE:\n"
        f"{json.dumps(existing_evidence, indent=2)}\n\n"

        "REMAINING KNOWLEDGE GAPS:\n"
        f"{json.dumps(evaluation['knowledge_gaps'], indent=2)}\n\n"

        "Prioritise gaps directly relevant to this "
        "research question.\n"

        "Collect new evidence rather than repeating "
        "previously accepted evidence.\n"

        "Retrieve and verify source material before "
        "extracting quotations.\n"

        "Report unresolved uncertainties honestly."
    )
