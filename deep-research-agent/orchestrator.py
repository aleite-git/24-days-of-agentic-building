from schemas import ResearchPlan
from tools import SEARCH_TOOL, search_web
import json


def execute_plan(client, model,plan: ResearchPlan):

    questions = sorted(plan.questions,
                       key=lambda q: q.priority)


    print(f"\n--- EXECUTING RESEARCH PLAN FOR OBJECTIVE: {plan.objective} ---")
    results = []

    for question in questions:
        print (f"\nExecuting question {question.priority}")
        #print(f"\nQuestion: {question.question}")
        #print(f"\nRationale: {question.rationale}")
        
        response = client.responses.create(
            model=model,
            instructions=(
                "You are a research assistant. "
                "Answer the specific research question"
                "in the context of the overall objective."
                "Acknowledge uncertainty where appropriate."
            ),
            input=(
                f"Overall objective: {plan.objective}\n"
                f"Research question: {question.question}\n"
                f"Rationale: {question.rationale}"
            ),
            tools=[SEARCH_TOOL],
            tool_choice="required"
        )

        #print("\n--- ANSWER ---")
        #print(response.output_text)
        print("\n --- MODEL OUTPUT ITEMS ---")
        tool_outputs = []
        for item in response.output:
            if item.type == "function_call":
                if item.name =="search_web":

                    arguments = json.loads(item.arguments)
                    print("\n--- SEARCH QUERY ---")
                    print(arguments["query"])

                    search_results = search_web(
                        arguments["query"]
                    )

                    print ("\n--- SEARCH RESULTS ---")
                    print(search_results)
                    tool_outputs.append({
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": json.dumps(search_results)
                    })

        response = client.responses.create(
             model = model,
             previous_response_id = response.id,
             instructions = (
                 "Answer the research question usgin the "
                 "provided search results. Cite relevant source URLs. "
                 "Acknowledge missing information and uncertainty. "
                 "Do not invent sources."
             ),
             input = tool_outputs,
             tools = [SEARCH_TOOL],
             tool_choice = "none"
        )

        results.append({
            "question": question.question,
            "priority": question.priority,
            "answer": response.output_text
        })

    return results