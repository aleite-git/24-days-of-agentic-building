import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI()
model = os.environ["OPENAI_MODEL"]


objective = input("What would you like to research? ")

print("\n--- RESEARCH OBJECTIVE ---")
print(objective)

print("\n--- MODEL ---")
print(model)


response = client.responses.create(
    model=model,
    instructions="You are a research assistant.",
    input=objective,
)

print("\n--- RESEARCH RESPONSE ---")
print(response.output_text)