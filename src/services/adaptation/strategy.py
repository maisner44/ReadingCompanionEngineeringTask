from abc import ABC, abstractmethod
from typing import List, Tuple, Dict
from ...domain.enums import RubricType
from ...domain.models.reader import ReaderProfile


class ToneConfig:
    def __init__(self, encouragement_level: float, challenge_level: float, 
                 formality: float, personalization: bool):
        self.encouragement_level = encouragement_level
        self.challenge_level = challenge_level
        self.formality = formality
        self.personalization = personalization


class AdaptationStrategy(ABC):
    @abstractmethod
    def select_rubrics(self, profile: ReaderProfile) -> List[Tuple[RubricType, float]]:
        pass
    
    @abstractmethod
    def calculate_difficulty(self, profile: ReaderProfile) -> float:
        pass
    
    @abstractmethod
    def get_tone(self, profile: ReaderProfile) -> ToneConfig:
        pass


class AdaptationEngine:
    def __init__(self):
        self.strategies: Dict[str, AdaptationStrategy] = {}
    
    def register_strategy(self, name: str, strategy: AdaptationStrategy):
        self.strategies[name] = strategy
    
    def get_strategy_for_profile(self, profile: ReaderProfile) -> AdaptationStrategy:
        if profile.current_streak == 0:
            return self.strategies.get("broken", self.strategies.get("early"))
        elif profile.current_streak <= 2:
            return self.strategies.get("early")
        elif profile.current_streak <= 5:
            return self.strategies.get("mid")
        else:
            return self.strategies.get("long")
