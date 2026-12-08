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

class Evidence(BaseModel):
    model_config = {"extra": "forbid"}

    claim:str
    supporting_quote: str
    source_url: str
    limitation: str

class ResearchFindings(BaseModel):
    model_config = {"extra": "forbid"}

    research_question: str
    summary: str
    evidence: list[Evidence]
    knowledge_gaps: list[str]
