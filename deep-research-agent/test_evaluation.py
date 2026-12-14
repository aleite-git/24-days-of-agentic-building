
from schemas import Evidence
from evaluation import (
    EvaluationCriteria,
    evaluate_research
)


criteria = EvaluationCriteria()


def create_evidence(url: str) -> Evidence:

    return Evidence(
        claim="Example research claim.",
        supporting_quote="Example supporting quotation.",
        source_url=url,
        limitation="Example limitation."
    )


source_a = create_evidence("https://example.com/a")
source_b = create_evidence("https://example.com/b")


def run_test(
    name: str,
    verified: list[Evidence],
    rejected: list[Evidence],
    expected: bool
):

    result = evaluate_research(
        verified,
        rejected,
        [],
        criteria
    )

    print(f"\n--- {name} ---")
    print(result)

    assert result.sufficient == expected, (
        f"{name}: Unexpected evaluation result."
    )

    print("TEST PASSED")


run_test(
    "Test 1: Sufficient evidence",
    [source_a, source_b, source_a, source_b],
    [source_a],
    True
)

run_test(
    "Test 2: Too little evidence",
    [source_a],
    [],
    False
)

run_test(
    "Test 3: Poor source diversity",
    [source_a, source_a, source_a, source_a],
    [],
    False
)

run_test(
    "Test 4: Low verification rate",
    [source_a, source_b, source_a],
    [source_a, source_b],
    False
)

run_test(
    "Test 5: No evidence",
    [],
    [],
    False
)

print("\nAll tests passed.")



