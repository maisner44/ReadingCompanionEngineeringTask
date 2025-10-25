from typing import List, Tuple
from .strategy import AdaptationStrategy, ToneConfig
from ...domain.enums import RubricType
from ...domain.models.reader import ReaderProfile


class LongStreakStrategy(AdaptationStrategy):
    def select_rubrics(self, profile: ReaderProfile) -> List[Tuple[RubricType, float]]:
        weights = {}
        
        if profile.age <= 8:
            weights[RubricType.INFERENTIAL] = 0.35
            weights[RubricType.LITERAL] = 0.35
            weights[RubricType.VOCABULARY] = 0.2
            weights[RubricType.PREDICTION] = 0.1
        elif profile.age <= 11:
            weights[RubricType.INFERENTIAL] = 0.4
            weights[RubricType.VOCABULARY] = 0.2
            weights[RubricType.LITERAL] = 0.2
            weights[RubricType.PREDICTION] = 0.15
            weights[RubricType.THEME_TONE] = 0.05
        else:
            weights[RubricType.INFERENTIAL] = 0.3
            weights[RubricType.THEME_TONE] = 0.25
            weights[RubricType.VOCABULARY] = 0.2
            weights[RubricType.PREDICTION] = 0.15
            weights[RubricType.LITERAL] = 0.1
        
        if profile.weaknesses:
            for rubric_name, score in profile.weaknesses.items():
                if score < 0.6:
                    try:
                        rubric = RubricType[rubric_name.upper()]
                        weights[rubric] = weights.get(rubric, 0) + 0.15
                    except KeyError:
                        pass
        
        weights[RubricType.INFERENTIAL] = weights.get(RubricType.INFERENTIAL, 0) + 0.1
        weights[RubricType.LITERAL] = max(0, weights.get(RubricType.LITERAL, 0) - 0.1)
        
        total = sum(weights.values())
        if total > 0:
            return [(rubric, weight / total) for rubric, weight in weights.items()]
        return [(RubricType.INFERENTIAL, 1.0)]
    
    def calculate_difficulty(self, profile: ReaderProfile) -> float:
        base_difficulty = 0.6
        
        age_adjustment = (profile.age - 7) * 0.03
        base_difficulty += age_adjustment
        
        if profile.strengths:
            avg_strength = sum(profile.strengths.values()) / len(profile.strengths)
            base_difficulty += avg_strength * 0.2
        
        streak_bonus = min((profile.current_streak - 5) * 0.03, 0.15)
        base_difficulty += streak_bonus
        
        return max(0.5, min(0.9, base_difficulty))
    
    def get_tone(self, profile: ReaderProfile) -> ToneConfig:
        return ToneConfig(
            encouragement_level=0.7,
            challenge_level=0.8,
            formality=0.4,
            personalization=True
        )
