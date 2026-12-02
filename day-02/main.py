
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



from research import create_researcher

researcher = create_researcher()

questions = sorted(
    plan.questions,
    key=lambda q: q.priority
)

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
