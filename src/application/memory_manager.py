from datetime import datetime, timedelta
from typing import Optional
from ..domain.models.reader import ReaderProfile
from ..domain.models.session import ReadingSession
from ..domain.enums import RubricType
from ..infrastructure.database.repository import DatabaseRepository


class MemoryManager:
    def __init__(self, repository: DatabaseRepository):
        self.repository = repository
    
    def load_reader_profile(self, reader_id: str) -> Optional[ReaderProfile]:
        return self.repository.get_reader_profile(reader_id)
    
    def save_reader_profile(self, profile: ReaderProfile) -> bool:
        return self.repository.save_reader_profile(profile)
    
    def save_session(self, session: ReadingSession) -> bool:
        return self.repository.save_session(session)
    
    def update_reader_progress(self, reader_id: str, rubric_type: RubricType, score: float) -> bool:
        profile = self.load_reader_profile(reader_id)
        if not profile:
            return False
        
        rubric_name = rubric_type.value
        
        if rubric_name not in profile.strengths:
            profile.strengths[rubric_name] = score
        else:
            current = profile.strengths[rubric_name]
            profile.strengths[rubric_name] = (current * 0.7) + (score * 0.3)
        
        if profile.strengths[rubric_name] < 0.6:
            profile.weaknesses[rubric_name] = profile.strengths[rubric_name]
        elif rubric_name in profile.weaknesses:
            del profile.weaknesses[rubric_name]
        
        profile.total_sessions += 1
        
        return self.repository.save_reader_profile(profile)
    
    def update_streak(self, reader_id: str) -> bool:
        profile = self.load_reader_profile(reader_id)
        if not profile:
            return False
        
        today = datetime.now().date()
        
        if profile.last_session_date:
            last_date = profile.last_session_date.date() if isinstance(profile.last_session_date, datetime) else profile.last_session_date
            days_diff = (today - last_date).days
            
            if days_diff == 0:
                pass
            elif days_diff == 1:
                profile.current_streak += 1
                if profile.current_streak > profile.longest_streak:
                    profile.longest_streak = profile.current_streak
            else:
                profile.current_streak = 1
        else:
            profile.current_streak = 1
        
        profile.last_session_date = datetime.now()
        
        if profile.current_streak > profile.longest_streak:
            profile.longest_streak = profile.current_streak
        
        return self.repository.save_reader_profile(profile)
