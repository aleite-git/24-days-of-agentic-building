
from dotenv import load_dotenv
from agents import Agent, Runner
from models import get_model
from schemas import ResearchPlan
from datetime import date
from verification import verify_quote
from tools import SOURCE_CACHE
from research import create_researcher
from collections import Counter
from urllib.parse import urlparse
import json
from evaluation import evaluate_research
from tools import (
    reset_research_budget,
    get_research_budget
)

load_dotenv()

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

reset_research_budget(
    max_searches=3,
    max_reads=5
)

result = Runner.run_sync(
    planner,
    "Investigate whether nuclear energy is a good "
    "solution for powering AI data centres.",
    max_turns=3
)

plan = result.final_output

print("\n--- RESEARCH PLAN ---")
print(plan.model_dump_json(indent=2))

print("\n--- OUTPUT TYPE ---")
print(type(plan))


print("\n--- PRIORITISED RESEARCH QUESTIONS ---")

questions = sorted(
    plan.questions,
    key=lambda q: q.priority
)

for question in questions:
    print(question.priority, question.question)

researcher = create_researcher()

first_question = questions[0]

print("\n--- SELECTED RESEARCH QUESTION ---")
print(first_question.question)

print("\n--- RATIONALE ---")
print(first_question.rationale)

research_input = (
    f"Overall objective: {plan.objective}\n\n"
    f"Research question: {first_question.question}\n\n"
    f"Why this matters: {first_question.rationale}"
)

research_result = Runner.run_sync(
    researcher,
    research_input,
    max_turns=15
)

print("\n--- RESEARCH FINDINGS ---")
print(research_result.final_output)

planner_usage = result.context_wrapper.usage
research_usage = research_result.context_wrapper.usage

print("\n--- COMBINED USAGE ---")

print(
    "Requests:",
    planner_usage.requests + research_usage.requests
)

print(
    "Input tokens:",
    planner_usage.input_tokens + research_usage.input_tokens
)

print(
    "Output tokens:",
    planner_usage.output_tokens + research_usage.output_tokens
)

print(
    "Total tokens:",
    planner_usage.total_tokens + research_usage.total_tokens
)


# experiment A.

findings = research_result.final_output

MIN_CREDIBILITY = 4
MIN_RELEVANCE = 4

accepted_evidence = []
rejected_evidence = []

verified_count = 0

print("\n--- EVIDENCE VERIFICATION ---")

for evidence in findings.evidence:
    reasons = []

    quote_verified = verify_quote(
        evidence.source_url,
        evidence.supporting_quote
    )

    if quote_verified:
        verified_count += 1

    if evidence.credibility_score < MIN_CREDIBILITY:
        reasons.append("Insufficient credibility")

    if evidence.relevance_score < MIN_RELEVANCE:
        reasons.append("Insufficient relevance")

    if not quote_verified:
        if evidence.source_url not in SOURCE_CACHE:
            reasons.append("Source not found in cache")
        else:
            reasons.append("Quotation not found in source")

    print(f"\nClaim: {evidence.claim}")
    print(f"Source: {evidence.source_url}")
    print(f"Quote verified: {quote_verified}")

    if reasons:
        rejected_evidence.append(evidence)
        print("Decision: REJECTED")

        for reason in reasons:
            print(f"Reason: {reason}")

    else:
        accepted_evidence.append(evidence)
        print("Decision: ACCEPTED")


print("\n--- EVIDENCE QUALITY GATE ---")
print("Total evidence:", len(findings.evidence))
print("Verified quotations:", verified_count)
print("Accepted:", len(accepted_evidence))
print("Rejected:", len(rejected_evidence))

if findings.evidence:
    verification_rate = (
        verified_count / len(findings.evidence)
    ) * 100

    print(f"Quotation verification rate: {verification_rate:.1f}%")


# Experiment B. 



unique_sources = {
    evidence.source_url
    for evidence in accepted_evidence
}

domains = Counter(
    urlparse(evidence.source_url).hostname
    for evidence in accepted_evidence
)

print("\n--- SOURCE DIVERSITY ---")
print("Unique URLs:", len(unique_sources))
print("Unique hostnames:", len(domains))

for domain, count in domains.most_common():
    print(f"{domain}: {count} evidence items")

print("\n--- RESEARCH BUDGET ---")
print(json.dumps(get_research_budget(), indent=2))