
import os
from dotenv import load_dotenv
from openai import OpenAI
from planner import create_plan
from orchestrator import execute_plan
from tools import SOURCE_CACHE
load_dotenv()

client = OpenAI()
model = os.environ["OPENAI_MODEL"]

objective = input("What would you like to research? ")

plan = create_plan(client, model, objective)

print("\n--- RESEARCH OBJECTIVE ---")
print(plan.objective)

print("\n---- EXECUTING RESEARCH PLAN ----")
results =  execute_plan(client, model, plan)

print("\n--- RESEARCH RESULTS ---")

for result in results:

    findings = result["findings"]

    print(f"\nQuestion: {result['question']}")

    print("\n--- SUMMARY ---")
    print(findings.summary)

    print("\n--- EVIDENCE ---")
    print("Evidence items:", len(findings.evidence))

    for evidence in findings.evidence:
        print(f"\nClaim: {evidence.claim}")
        print(f"Quote: {evidence.supporting_quote}")
        print(f"Source: {evidence.source_url}")
        print(f"Limitation: {evidence.limitation}")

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
