from pydantic import BaseModel, Field


class ResearchQuestion(BaseModel):
    question: str
    rationale: str
    priority: int = Field(ge=1, le=5)


class ResearchPlan(BaseModel):
    objective: str
    questions: list[ResearchQuestion] = Field(
        min_length=3,
        max_length=5
    )
    success_criteria: list[str]