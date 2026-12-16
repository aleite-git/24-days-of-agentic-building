
from unittest.mock import patch

from schemas import (
    ResearchPlan,
    ResearchQuestion,
    ResearchFindings,
    Evidence
)

from budget import ResearchBudget
from evaluation import (
    EvaluationCriteria,
    evaluate_research
)

from orchestrator import (
    execute_plan,
    LLM_CALLS_PER_QUESTION
)


def fake_research_question(
    client,
    model,
    objective,
    question,
    budget,
    criteria,
    followup_context=""
):

    # Simulate LLM resource consumption

    for _ in range(LLM_CALLS_PER_QUESTION):
        if not budget.consume_llm_call():
            return None

    if not budget.consume_search():
        return None

    # Simulate different research outcomes

    if followup_context:
        urls = [
            "https://example.com/c",
            "https://example.com/c"
        ]

    elif question.priority == 1:
        urls = [
            "https://example.com/a",
            "https://example.com/a"
        ]

    else:
        urls = [
            "https://example.com/a",
            "https://example.com/a",
            "https://example.com/b",
            "https://example.com/b"
        ]

    evidence = [
        Evidence(
            claim=f"Example claim {index}",
            supporting_quote=f"Example quote {index}",
            source_url=url,
            limitation="Simulated evidence."
        )
        for index, url in enumerate(urls)
    ]

    findings = ResearchFindings(
        research_question=question.question,
        summary="Simulated research findings.",
        evidence=evidence,
        knowledge_gaps=[]
    )

    evaluation = evaluate_research(
        evidence,
        [],
        [],
        criteria
    )

    return {
        "question": question.question,
        "priority": question.priority,
        "findings": findings,
        "verified_evidence": evidence,
        "rejected_evidence": [],
        "evaluation": evaluation
    }


plan = ResearchPlan(
    objective="Test adaptive research",
    questions=[
        ResearchQuestion(
            question="Question 1",
            rationale="Initially insufficient",
            priority=1
        ),
        ResearchQuestion(
            question="Question 2",
            rationale="Initially sufficient",
            priority=2
        )
    ]
)

budget = ResearchBudget()
criteria = EvaluationCriteria()

with patch(
    "orchestrator.research_question",
    side_effect=fake_research_question
):

    results = execute_plan(
        None,
        None,
        plan,
        budget,
        criteria
    )


print("\n--- TEST RESULTS ---")

for result in results:

    print("Question:", result["question"])
    print("Attempts:", result["attempts"])
    print("Sufficient:", result["evaluation"].sufficient)
    print("Verified:", result["evaluation"].verified_count)
    print()


assert len(results) == 2

assert results[0]["attempts"] == 2
assert results[1]["attempts"] == 1

assert results[0]["evaluation"].sufficient
assert results[1]["evaluation"].sufficient

assert budget.llm_calls == 3 * LLM_CALLS_PER_QUESTION
assert budget.searches == 3

print("Simulated LLM calls:", budget.llm_calls)
print("Simulated searches:", budget.searches)

print("\nAll adaptive research tests passed.")


print("\n--- TEST: LLM BUDGET EXHAUSTION ---")

budget = ResearchBudget(max_llm_calls=7)

with patch(
    "orchestrator.research_question",
    side_effect=fake_research_question
):

    results = execute_plan(
        None,
        None,
        plan,
        budget,
        criteria
    )

assert len(results) == 2

assert results[0]["attempts"] == 1
assert results[1]["attempts"] == 1

assert not results[0]["evaluation"].sufficient
assert results[1]["evaluation"].sufficient

assert budget.llm_calls == 6

print("LLM budget exhaustion test passed.")


print("\n--- TEST: SEARCH BUDGET EXHAUSTION ---")

budget = ResearchBudget(
    max_llm_calls=20,
    max_searches=2
)

with patch(
    "orchestrator.research_question",
    side_effect=fake_research_question
):

    results = execute_plan(
        None,
        None,
        plan,
        budget,
        criteria
    )

assert len(results) == 2

assert results[0]["attempts"] == 1
assert results[1]["attempts"] == 1

assert not results[0]["evaluation"].sufficient

assert budget.llm_calls == 6
assert budget.searches == 2

print("Search budget exhaustion test passed.")


def fake_unsuccessful_followup(
    client,
    model,
    objective,
    question,
    budget,
    criteria,
    followup_context=""
):

    result = fake_research_question(
        client,
        model,
        objective,
        question,
        budget,
        criteria,
        followup_context
    )

    if result is None:
        return None

    if followup_context:

        result["verified_evidence"] = []
        result["rejected_evidence"] = []
        result["findings"].evidence = []

        result["evaluation"] = evaluate_research(
            [],
            [],
            result["findings"].knowledge_gaps,
            criteria
        )

    return result



print("\n--- TEST: MAXIMUM FOLLOW-UPS ---")

budget = ResearchBudget()

with patch(
    "orchestrator.research_question",
    side_effect=fake_unsuccessful_followup
):

    results = execute_plan(
        None,
        None,
        plan,
        budget,
        criteria
    )

assert len(results) == 2

assert results[0]["attempts"] == 2
assert results[1]["attempts"] == 1

assert not results[0]["evaluation"].sufficient
assert results[0]["evaluation"].verified_count == 2

assert budget.llm_calls == 9
assert budget.searches == 3

print("Maximum follow-ups test passed.")

print("\nAll termination tests passed.")

