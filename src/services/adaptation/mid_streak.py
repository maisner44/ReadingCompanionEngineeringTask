from typing import List, Tuple
from .strategy import AdaptationStrategy, ToneConfig
from ...domain.enums import RubricType
from ...domain.models.reader import ReaderProfile


class MidStreakStrategy(AdaptationStrategy):
    def select_rubrics(self, profile: ReaderProfile) -> List[Tuple[RubricType, float]]:
        weights = {}
        
        if profile.age <= 8:
            weights[RubricType.LITERAL] = 0.5
            weights[RubricType.VOCABULARY] = 0.25
            weights[RubricType.INFERENTIAL] = 0.2
            weights[RubricType.PREDICTION] = 0.05
        elif profile.age <= 11:
            weights[RubricType.LITERAL] = 0.35
            weights[RubricType.INFERENTIAL] = 0.3
            weights[RubricType.VOCABULARY] = 0.2
            weights[RubricType.PREDICTION] = 0.15
        else:
            weights[RubricType.INFERENTIAL] = 0.35
            weights[RubricType.LITERAL] = 0.25
            weights[RubricType.VOCABULARY] = 0.2
            weights[RubricType.PREDICTION] = 0.15
            weights[RubricType.THEME_TONE] = 0.05
        
        if profile.weaknesses:
            for rubric_name, score in profile.weaknesses.items():
                if score < 0.6:
                    try:
                        rubric = RubricType[rubric_name.upper()]
                        weights[rubric] = weights.get(rubric, 0) + 0.15
                    except KeyError:
                        pass
        
        total = sum(weights.values())
        if total > 0:
            return [(rubric, weight / total) for rubric, weight in weights.items()]
        return [(RubricType.LITERAL, 1.0)]
    
    def calculate_difficulty(self, profile: ReaderProfile) -> float:
        base_difficulty = 0.45
        
        age_adjustment = (profile.age - 7) * 0.03
        base_difficulty += age_adjustment
        
        if profile.strengths:
            avg_strength = sum(profile.strengths.values()) / len(profile.strengths)
            base_difficulty += avg_strength * 0.15
        
        streak_bonus = min(profile.current_streak * 0.02, 0.1)
        base_difficulty += streak_bonus
        
        return max(0.3, min(0.7, base_difficulty))
    
    def get_tone(self, profile: ReaderProfile) -> ToneConfig:
        return ToneConfig(
            encouragement_level=0.8,
            challenge_level=0.5,
            formality=0.3,
            personalization=True
        )
