
from dotenv import load_dotenv
from agents import Agent, Runner
from models import get_model
from schemas import ResearchPlan
from datetime import date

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


print("\n\n--- PRIORITISED RESEARCH QUESTIONS ---")

for question in sorted(plan.questions, key=lambda q: q.priority):
    print(question.priority, question.question)