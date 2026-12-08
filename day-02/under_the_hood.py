
import os
from dotenv import load_dotenv
from openai import OpenAI
import json

load_dotenv()

client = OpenAI()

def calculate_profit(revenue: float, costs: float) -> float:
    print("[PYTHON FUNCTION EXECUTED]")
    return revenue - costs

tools = [
    {
        "type": "function",
        "name": "calculate_profit",
        "description": "Calculate profit given revenue and costs.",
        "parameters": {
            "type": "object",
            "properties": {
                "revenue": {
                    "type": "number"
                },
                "costs": {
                    "type": "number"
                }
            },
            "required": ["revenue", "costs"],
            "additionalProperties": False
        },
        "strict": True
    }
]


response = client.responses.create(
    model=os.environ["OPENAI_MODEL"],
    instructions="You are a business assistant.",
    input=(
        "Calculate the profit for each of these companies "
        "using the calculator tool. "
        "Company A: revenue 15000, costs 4200. "
        "Company B: revenue 25000, costs 18000. "
        "Company C: revenue 50000, costs 32000. "
        "Then compare their profits."
    ),
    tools=tools,
    tool_choice="auto"
)

MAX_TURNS = 5

for turn in range(1, MAX_TURNS + 1):

    print(f"\n--- TURN {turn} ---")

    tool_calls = [
        item
        for item in response.output
        if item.type == "function_call"
    ]

    # Stop if the model has finished
    if not tool_calls:
        print("\n--- FINAL ANSWER ---")
        print(response.output_text)
        break

    if turn == MAX_TURNS:
        print("Maximum turns reached.")
        break

    tool_outputs = []

    for item in tool_calls:

        print("Requested tool:", item.name)

        arguments = json.loads(item.arguments)

        if item.name == "calculate_profit":

            result = calculate_profit(**arguments)

            print("Tool result:", result)

        else:
            result = "Unknown tool"

        tool_outputs.append({
            "type": "function_call_output",
            "call_id": item.call_id,
            "output": str(result)
        })

    response = client.responses.create(
        model=os.environ["OPENAI_MODEL"],
        instructions="You are a business assistant.",
        previous_response_id=response.id,
        input=tool_outputs,
        tools=tools,
        tool_choice="auto"
    )
