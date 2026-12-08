
from datetime import date

from dotenv import load_dotenv
from agents import Agent, Runner

from models import get_model
from schemas import ResearchPlan
from orchestrator import execute_research_plan


load_dotenv()


# -------------------------
# RESEARCH OBJECTIVE
# -------------------------

objective = (
    "Investigate whether nuclear energy is a good "
    "solution for powering AI data centres."
)


# -------------------------
# RESEARCH PLANNER
# -------------------------

planner = Agent(
    name="Research Planner",
    model=get_model(),
    instructions=(
        "You are an expert research planner. "
        f"Today's date is {date.today().isoformat()}. "
        "Break the user's objective into 3 to 5 "
        "distinct research questions. "
        "Explain why each question matters. "
        "Assign priority 1 to the most important question. "
        "Define clear success criteria. "
        "Do not conduct the research yet."
    ),
    output_type=ResearchPlan
)

planner_result = Runner.run_sync(
    planner,
    objective,
    max_turns=3
)

plan = planner_result.final_output

print("\n--- RESEARCH PLAN ---")
print(plan.model_dump_json(indent=2))


# -------------------------
# EXECUTE RESEARCH PLAN
# -------------------------

results = execute_research_plan(plan)


# -------------------------
# AGGREGATE RESULTS
# -------------------------

completed = [
    r for r in results
    if r["status"] == "completed"
]

failed = [
    r for r in results
    if r["status"] == "failed"
]

sufficient = [
    r for r in completed
    if r["evaluation"]["sufficient"]
]

insufficient = [
    r for r in completed
    if not r["evaluation"]["sufficient"]
]

all_evidence = [
    evidence
    for result in completed
    for evidence in result["verification"]["accepted"]
]

all_gaps = [
    gap
    for result in completed
    for gap in result["findings"].knowledge_gaps
]


# -------------------------
# EXECUTION SUMMARY
# -------------------------

print("\n--- RESEARCH EXECUTION SUMMARY ---")

print("Planned questions:", len(plan.questions))
print("Completed questions:", len(completed))
print("Failed questions:", len(failed))
print("Sufficient questions:", len(sufficient))
print("Insufficient questions:", len(insufficient))
print("Accepted evidence items:", len(all_evidence))
print("Reported knowledge gaps:", len(all_gaps))


# -------------------------
# QUESTION STATUS
# -------------------------

print("\n--- QUESTION STATUS ---")

for result in results:

    print(f"\nQuestion: {result['question']}")

    if result["status"] == "failed":
        print("Status: FAILED")
        print("Error:", result["error"])
        continue

    evaluation = result["evaluation"]

    if evaluation["sufficient"]:
        print("Status: SUFFICIENT")
    else:
        print("Status: INSUFFICIENT")

        for issue in evaluation["issues"]:
            print(f"- {issue}")

    print(
        "Accepted evidence:",
        evaluation["accepted_evidence"]
    )

    print(
        "Verification rate:",
        f"{evaluation['verification_rate']:.1%}"
    )


# -------------------------
# KNOWLEDGE GAPS
# -------------------------

print("\n--- ALL KNOWLEDGE GAPS ---")

for i, gap in enumerate(all_gaps, start=1):
    print(f"{i}. {gap}")


# -------------------------
# RESOURCE USAGE
# -------------------------

planner_usage = planner_result.context_wrapper.usage

total_usage = {
    "requests": planner_usage.requests,
    "input_tokens": planner_usage.input_tokens,
    "output_tokens": planner_usage.output_tokens,
    "total_tokens": planner_usage.total_tokens
}

for result in completed:

    for key in total_usage:
        total_usage[key] += result["usage"][key]

total_searches = sum(
    r["budget"]["searches_used"]
    for r in results
)

total_reads = sum(
    r["budget"]["reads_used"]
    for r in results
)

total_cache_hits = sum(
    r["budget"]["cache_hits"]
    for r in results
)

print("\n--- TOTAL RESOURCE USAGE ---")

for key, value in total_usage.items():
    print(f"{key}: {value:,}")

print("Searches:", total_searches)
print("Webpage retrieval attempts:", total_reads)
print("Cache hits:", total_cache_hits)

if failed:
    print(
        "Warning: Token usage excludes failed "
        "research executions."
    )
