from pydantic import BaseModel, Field
from typing import Literal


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



from typing import Literal


class Evidence(BaseModel):
    claim: str
    supporting_quote: str
    source_url: str
    source_title: str

    source_type: Literal[
        "government",
        "academic",
        "industry",
        "news",
        "opinion",
        "other"
    ]

    credibility_score: int = Field(ge=1, le=5)
    relevance_score: int = Field(ge=1, le=5)

    assessment: str
    limitations: list[str]


class ResearchFindings(BaseModel):
    research_question: str
    summary: str
    evidence: list[Evidence]
    contradictions: list[str]
    knowledge_gaps: list[str]
    confidence: Literal["low", "medium", "high"]



class Evidence(BaseModel):
    claim: str
    supporting_quote: str
    source_url: str
    source_title: str

    source_type: Literal[
        "government",
        "academic",
        "institutional",
        "industry",
        "news",
        "opinion",
        "other"
    ]

    claim_type: Literal[
        "fact",
        "estimate",
        "projection",
        "opinion"
    ]

    credibility_score: int = Field(ge=1, le=5)
    relevance_score: int = Field(ge=1, le=5)

    assessment: str
    limitations: list[str]

class ResearchFindings(BaseModel):
    research_question: str
    summary: str
    evidence: list[Evidence]
    contradictions: list[str]
    knowledge_gaps: list[str]
    confidence: Literal["low", "medium", "high"]

