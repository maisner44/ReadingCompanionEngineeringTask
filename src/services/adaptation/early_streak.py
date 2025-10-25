from typing import List, Tuple
from .strategy import AdaptationStrategy, ToneConfig
from ...domain.enums import RubricType
from ...domain.models.reader import ReaderProfile


class EarlyStreakStrategy(AdaptationStrategy):
    def select_rubrics(self, profile: ReaderProfile) -> List[Tuple[RubricType, float]]:
        weights = []
        
        if profile.age <= 8:
            weights = [
                (RubricType.LITERAL, 0.7),
                (RubricType.VOCABULARY, 0.2),
                (RubricType.INFERENTIAL, 0.1)
            ]
        elif profile.age <= 11:
            weights = [
                (RubricType.LITERAL, 0.5),
                (RubricType.VOCABULARY, 0.25),
                (RubricType.INFERENTIAL, 0.15),
                (RubricType.PREDICTION, 0.1)
            ]
        else:
            weights = [
                (RubricType.LITERAL, 0.4),
                (RubricType.INFERENTIAL, 0.3),
                (RubricType.VOCABULARY, 0.2),
                (RubricType.PREDICTION, 0.1)
            ]
        
        return weights
    
    def calculate_difficulty(self, profile: ReaderProfile) -> float:
        base_difficulty = 0.3
        
        age_adjustment = (profile.age - 7) * 0.03
        base_difficulty += age_adjustment
        
        if profile.strengths:
            avg_strength = sum(profile.strengths.values()) / len(profile.strengths)
            base_difficulty += avg_strength * 0.1
        
        return max(0.2, min(0.5, base_difficulty))
    
    def get_tone(self, profile: ReaderProfile) -> ToneConfig:
        return ToneConfig(
            encouragement_level=0.9,
            challenge_level=0.3,
            formality=0.2,
            personalization=False
        )
