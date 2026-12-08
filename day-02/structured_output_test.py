
import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

load_dotenv()

client = OpenAI()


class Company(BaseModel):
    model_config = {"extra": "forbid"}
    name: str
    revenue: float
    costs: float
    profit: float


schema = Company.model_json_schema()

print("\n--- PYDANTIC GENERATED SCHEMA ---")
print(schema)


response = client.responses.create(
    model=os.environ["OPENAI_MODEL"],
    instructions="You are a business assistant.",
    input=(
        "Company A has revenue of 15000 "
        "and costs of 4200. "
        "Calculate its profit."
    ),
    text={
        "format": {
            "type": "json_schema",
            "name": "Company",
            "schema": schema,
            "strict": True
        }
    }
)

print("\n--- MODEL OUTPUT ---")
print(response.output_text)

print("\n--- OUTPUT TYPE ---")
print(type(response.output_text))



company = Company.model_validate_json(
    response.output_text
)

print("\n--- VALIDATED PYDANTIC OBJECT ---")
print(company)

print("\n--- OBJECT TYPE ---")
print(type(company))

print("\n--- INDIVIDUAL FIELDS ---")
print("Name:", company.name)
print("Revenue:", company.revenue)
print("Costs:", company.costs)
print("Profit:", company.profit)

print("\n--- INDEPENDENT VERIFICATION ---")

expected_profit = company.revenue - company.costs

print("LLM reported profit:", company.profit)
print("Python calculated profit:", expected_profit)
print("Verified:", company.profit == expected_profit)

company.profit = 99999

print("\n--- INCORRECT PROFIT EXPERIMENT ---")
print("Reported profit:", company.profit)
print("Verified:", company.profit == expected_profit)