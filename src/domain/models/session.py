from datetime import datetime
from typing import List, Tuple, Optional
from pydantic import BaseModel, Field
from .book import Book
from .question import Question, Answer


class ReadingContext(BaseModel):
    book: Book
    pages: Tuple[int, int]
    content: str = ""
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    clarification_needed: bool = False
    clarifying_questions: List[str] = Field(default_factory=list)


class ReadingSession(BaseModel):
    session_id: str
    reader_id: str
    book: Book
    page_range: Tuple[int, int]
    timestamp: datetime = Field(default_factory=datetime.now)
    questions: List[Question] = Field(default_factory=list)
    answers: List[Answer] = Field(default_factory=list)
    context: Optional[ReadingContext] = None
    context_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
