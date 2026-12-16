
import os
from dotenv import load_dotenv
from openai import OpenAI
from planner import create_plan
from orchestrator import execute_plan
from tools import SOURCE_CACHE
from budget import ResearchBudget
from evaluation import EvaluationCriteria
load_dotenv()

client = OpenAI()
model = os.environ["OPENAI_MODEL"]

budget = ResearchBudget (
    max_downloads= 15,
    max_searches=10,
    max_llm_calls=20
)

criteria = EvaluationCriteria(
    min_verified_evidence=3,
    min_distinct_sources=2,
    min_verification_rate=0.8
)

objective = input("What would you like to research? ")

plan = create_plan(client, model, objective, budget)

print("\n--- RESEARCH OBJECTIVE ---")
print(plan.objective)

print("\n---- EXECUTING RESEARCH PLAN ----")
results =  execute_plan(client, model, plan, budget, criteria)

print("\n--- RESEARCH RESULTS ---")


for result in results:

    findings = result["findings"]
    verified = result["verified_evidence"]
    rejected = result["rejected_evidence"]
    evaluation = result["evaluation"]

    total = len(findings.evidence)

    print(f"\nQuestion: {result['question']}")
    print(f"Research attempts: {result['attempts']}")

    print("\n--- SUMMARY (UNVERIFIED) ---")
    print(findings.summary)

    print("\n--- VERIFICATION SUMMARY ---")
    print("Total evidence:", total)
    print("Verified:", len(verified))
    print("Rejected:", len(rejected))

    if total > 0:
        rate = len(verified) / total * 100
        print(f"Verification rate: {rate:.1f}%")
    else:
        print("Verification rate: N/A")

    print("\n--- VERIFIED QUOTATIONS ---")

    for evidence in verified:
        print(f"\nClaim: {evidence.claim}")
        print(f"Quote: {evidence.supporting_quote}")
        print(f"Source: {evidence.source_url}")
        print(f"Limitation: {evidence.limitation}")

    print("\n--- REJECTED EVIDENCE ---")

    for evidence in rejected:
        print(f"\nClaim: {evidence.claim}")
        print(f"Quote: {evidence.supporting_quote}")
        print(f"Source: {evidence.source_url}")

    print("\n--- KNOWLEDGE GAPS ---")

    for gap in findings.knowledge_gaps:
        print(f"- {gap}")

    
    print("\n--- RESEARCH EVALUATION ---")

    print("Verified evidence:", evaluation.verified_count)
    print("Distinct sources:", evaluation.distinct_sources)
    print("Knowledge gaps:", evaluation.knowledge_gap_count)

    if evaluation.sufficient:
        print("Status: SUFFICIENT")
    else:
        print("Status: INSUFFICIENT")

        print("\nReasons:")

        for reason in evaluation.reasons:
            print(f"- {reason}")




print("\n--- SOURCE CACHE SUMMARY ---")

print("Cached webpages:", len(SOURCE_CACHE))

for url, content in SOURCE_CACHE.items():
    print(f"\nURL: {url}")
    print(f"Characters stored: {len(content):,}")

print("\nTotal characters cached:",
      sum(len(content) for content in SOURCE_CACHE.values()))



print("\n--- RESEARCH BUDGET SUMMARY ---")

print(
    f"LLM calls: "
    f"{budget.llm_calls}/{budget.max_llm_calls}"
)

print(
    f"Web searches: "
    f"{budget.searches}/{budget.max_searches}"
)

print(
    f"Webpage downloads: "
    f"{budget.downloads}/{budget.max_downloads}"
)

print("\n--- RESEARCH COVERAGE ---")

print(f"Planned questions: {len(plan.questions)}")
print(f"Processed questions: {len(results)}")
print(f"Unprocessed questions: {len(plan.questions) - len(results)}")



sufficient_count = sum(
    1
    for result in results
    if result["evaluation"].sufficient
)

insufficient_count = len(results) - sufficient_count

print("\n--- OVERALL RESEARCH EVALUATION ---")

print("Planned questions:", len(plan.questions))
print("Sufficient questions:", sufficient_count)
print("Insufficient questions:", insufficient_count)
print("Unprocessed questions:", len(plan.questions) - len(results))


total_attempts = sum(
    result["attempts"]
    for result in results
)

followup_attempts = total_attempts - len(results)

questions_revisited = sum(
    1
    for result in results
    if result["attempts"] > 1
)

print("\n--- ADAPTIVE RESEARCH SUMMARY ---")

print("Initial research attempts:", len(results))
print("Follow-up attempts:", followup_attempts)
print("Total research attempts:", total_attempts)
print("Questions revisited:", questions_revisited)


