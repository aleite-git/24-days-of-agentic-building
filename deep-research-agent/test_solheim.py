import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")

client = OpenAI(
    api_key=os.environ["SOLHEIM_API_KEY"],
    base_url=os.environ["SOLHEIM_BASE_URL"]
)
print(os.environ["SOLHEIM_API_KEY"])
print(os.environ["SOLHEIM_BASE_URL"])
print(os.environ["SOLHEIM_MODEL"])

model = os.environ["SOLHEIM_MODEL"]


response = client.responses.create(
    model=model,
    input="What is 2 + 2?"
)

print(response.output_text)
