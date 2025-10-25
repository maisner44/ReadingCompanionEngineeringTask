from typing import Dict, Optional
from pydantic import BaseModel, Field
from ..enums import RubricType


class Question(BaseModel):
    question_id: str
    rubric_type: RubricType
    difficulty: float = Field(ge=0.0, le=1.0)
    text: str
    context: str


class Answer(BaseModel):
    answer_id: str
    question_id: str
    text: str
    scores: Dict[str, float] = Field(default_factory=dict)
    effort_level: float = Field(default=0.0, ge=0.0, le=1.0)
    evaluation: str = ""


class RubricScore(BaseModel):
    score: float = Field(ge=0.0, le=1.0)
    correctness: float = Field(ge=0.0, le=1.0)
    completeness: float = Field(ge=0.0, le=1.0)
    insight: float = Field(ge=0.0, le=1.0)
    effort: float = Field(ge=0.0, le=1.0)
    reasoning: str
    feedback: str
