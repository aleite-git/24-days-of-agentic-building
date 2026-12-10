
import os
from dotenv import load_dotenv
from openai import OpenAI
from planner import create_plan
from orchestrator import execute_plan
from tools import SOURCE_CACHE
from budget import ResearchBudget
load_dotenv()

client = OpenAI()
model = os.environ["OPENAI_MODEL"]

budget = ResearchBudget (
    max_downloads= 15,
    max_searches=10,
    max_llm_calls=20
)

objective = input("What would you like to research? ")

plan = create_plan(client, model, objective, budget)

print("\n--- RESEARCH OBJECTIVE ---")
print(plan.objective)

print("\n---- EXECUTING RESEARCH PLAN ----")
results =  execute_plan(client, model, plan, budget)

print("\n--- RESEARCH RESULTS ---")


for result in results:

    findings = result["findings"]
    verified = result["verified_evidence"]
    rejected = result["rejected_evidence"]

    total = len(findings.evidence)

    print(f"\nQuestion: {result['question']}")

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

