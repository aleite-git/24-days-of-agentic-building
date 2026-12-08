
from agents import Runner
from agents.exceptions import MaxTurnsExceeded

from schemas import ResearchPlan, ResearchQuestion
from research import create_researcher
from verification import evaluate_evidence
from evaluation import evaluate_research
from tools import (
    reset_research_budget,
    get_research_budget
)


def research_question(
    plan: ResearchPlan,
    question: ResearchQuestion
) -> dict:

    reset_research_budget(
        max_searches=3,
        max_reads=5
    )

    researcher = create_researcher()

    research_input = (
        f"Overall objective: {plan.objective}\n\n"
        f"Research question: {question.question}\n\n"
        f"Why this matters: {question.rationale}\n\n"
        "Focus on this specific research question."
    )

    try:
        result = Runner.run_sync(
            researcher,
            research_input,
            max_turns=15
        )

    except MaxTurnsExceeded:
        return {
            "question": question.question,
            "status": "failed",
            "error": "Maximum turns exceeded",
            "budget": get_research_budget()
        }

    findings = result.final_output

    verification = evaluate_evidence(findings)

    evaluation = evaluate_research(
        findings,
        verification["accepted"],
        verification["verified_count"]
    )

    usage = result.context_wrapper.usage

    return {
        "question": question.question,
        "priority": question.priority,
        "status": "completed",
        "findings": findings,
        "verification": verification,
        "evaluation": evaluation,
        "budget": get_research_budget(),
        "usage": {
            "requests": usage.requests,
            "input_tokens": usage.input_tokens,
            "output_tokens": usage.output_tokens,
            "total_tokens": usage.total_tokens
        }
    }



def execute_research_plan(
    plan: ResearchPlan
) -> list[dict]:

    results = []

    questions = sorted(
        plan.questions,
        key=lambda q: q.priority
    )

    for i, question in enumerate(questions, start=1):

        print(
            f"\n--- RESEARCH QUESTION "
            f"{i}/{len(questions)} ---"
        )

        print(question.question)

        result = research_question(
            plan,
            question
        )

        results.append(result)

        if result["status"] == "failed":
            print("Research failed:", result["error"])
            continue

        evaluation = result["evaluation"]

        print("\n--- QUESTION EVALUATION ---")
        print("Sufficient:", evaluation["sufficient"])
        print("Accepted evidence:", evaluation["accepted_evidence"])
        print("Unique sources:", evaluation["unique_sources"])
        print("Confidence:", evaluation["confidence"])
        print("Budget:", result["budget"])

    return results
