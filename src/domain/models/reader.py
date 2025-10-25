from datetime import datetime
from typing import Dict, Optional
from pydantic import BaseModel, Field


class ReaderProfile(BaseModel):
    reader_id: str
    name: str
    age: int = Field(ge=5, le=18)
    grade_level: int = Field(ge=1, le=12)
    current_streak: int = Field(default=0, ge=0)
    longest_streak: int = Field(default=0, ge=0)
    last_session_date: Optional[datetime] = None
    strengths: Dict[str, float] = Field(default_factory=dict)
    weaknesses: Dict[str, float] = Field(default_factory=dict)
    total_sessions: int = Field(default=0, ge=0)
