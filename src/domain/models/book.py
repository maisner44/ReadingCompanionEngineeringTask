from typing import List, Optional
from pydantic import BaseModel, Field


class Book(BaseModel):
    isbn: Optional[str] = None
    title: str
    author: str
    reading_level: float = Field(ge=0.0, le=10.0)
    genres: List[str] = Field(default_factory=list)
    content_summary: str = ""
    page_count: Optional[int] = None
