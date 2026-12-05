
import os
from dotenv import load_dotenv
from openai import OpenAI
from planner import create_plan

load_dotenv()

client = OpenAI()
model = os.environ["OPENAI_MODEL"]

objective = input("What would you like to research? ")

plan = create_plan(client, model, objective)

print("\n--- RESEARCH OBJECTIVE ---")
print(plan.objective)

print("\n--- RESEARCH QUESTIONS ---")

for question in plan.questions:
    print(f"\nPriority: {question.priority}")
    print(f"Question: {question.question}")
    print(f"Rationale: {question.rationale}")
