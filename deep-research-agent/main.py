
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
    print(f"\n\n\n--- QUESTION {result['priority']} ---")
    print(f"Question: {result['question']}")
    print(f"Answer: {result['answer']}")
    print(f"--- END OF QUESTION {result['priority']} ---")

print("\n--- SOURCE CACHE SUMMARY ---")

print("Cached webpages:", len(SOURCE_CACHE))

for url, content in SOURCE_CACHE.items():
    print(f"\nURL: {url}")
    print(f"Characters stored: {len(content):,}")

print("\nTotal characters cached:",
      sum(len(content) for content in SOURCE_CACHE.values()))
