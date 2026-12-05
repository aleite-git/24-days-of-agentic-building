
from schemas import ResearchPlan


def create_plan(client, model, objective):

    response = client.responses.create(
        model=model,
        instructions=(
            "You are a research planner. "
            "Break the user's research objective into "
            "3 to 5 distinct research questions. "
            "Explain why each question matters. "
            "Assign priority 1 to the most important question. "
            "Do not conduct the research or answer "
            "the questions."
        ),
        input=objective,
        text={
            "format": {
                "type": "json_schema",
                "name": "ResearchPlan",
                "schema": ResearchPlan.model_json_schema(),
                "strict": True
            }
        }
    )

    plan = ResearchPlan.model_validate_json(
        response.output_text
    )

    return plan
