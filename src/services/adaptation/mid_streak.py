from typing import List, Tuple
from .strategy import AdaptationStrategy, ToneConfig
from ...domain.enums import RubricType
from ...domain.models.reader import ReaderProfile


class MidStreakStrategy(AdaptationStrategy):
    def select_rubrics(self, profile: ReaderProfile) -> List[Tuple[RubricType, float]]:
        weights = []
        
        if profile.age <= 8:
            weights = [
                (RubricType.LITERAL, 0.5),
                (RubricType.VOCABULARY, 0.25),
                (RubricType.INFERENTIAL, 0.2),
                (RubricType.PREDICTION, 0.05)
            ]
        elif profile.age <= 11:
            weights = [
                (RubricType.LITERAL, 0.35),
                (RubricType.INFERENTIAL, 0.3),
                (RubricType.VOCABULARY, 0.2),
                (RubricType.PREDICTION, 0.15)
            ]
        else:
            weights = [
                (RubricType.INFERENTIAL, 0.35),
                (RubricType.LITERAL, 0.25),
                (RubricType.VOCABULARY, 0.2),
                (RubricType.PREDICTION, 0.15),
                (RubricType.THEME_TONE, 0.05)
            ]
        
        adjusted_weights = self._adjust_for_weaknesses(weights, profile)
        return adjusted_weights
    
    def _adjust_for_weaknesses(self, weights: List[Tuple[RubricType, float]], 
                               profile: ReaderProfile) -> List[Tuple[RubricType, float]]:
        if not profile.weaknesses:
            return weights
        
        adjusted = []
        for rubric_type, weight in weights:
            rubric_name = rubric_type.value
            if rubric_name in profile.weaknesses and profile.weaknesses[rubric_name] < 0.6:
                weight += 0.1
            adjusted.append((rubric_type, weight))
        
        total = sum(w for _, w in adjusted)
        return [(r, w/total) for r, w in adjusted]
    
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
