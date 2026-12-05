from pydantic import BaseModel


class ResearchQuestion(BaseModel):
    model_config = {"extra": "forbid"}

    question: str
    rationale: str
    priority: int


class ResearchPlan(BaseModel):
    model_config = {"extra": "forbid"}

    objective: str
    questions: list[ResearchQuestion]