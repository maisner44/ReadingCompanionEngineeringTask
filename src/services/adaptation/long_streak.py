from typing import List, Tuple
from .strategy import AdaptationStrategy, ToneConfig
from ...domain.enums import RubricType
from ...domain.models.reader import ReaderProfile


class LongStreakStrategy(AdaptationStrategy):
    def select_rubrics(self, profile: ReaderProfile) -> List[Tuple[RubricType, float]]:
        weights = []
        
        if profile.age <= 8:
            weights = [
                (RubricType.INFERENTIAL, 0.35),
                (RubricType.LITERAL, 0.35),
                (RubricType.VOCABULARY, 0.2),
                (RubricType.PREDICTION, 0.1)
            ]
        elif profile.age <= 11:
            weights = [
                (RubricType.INFERENTIAL, 0.4),
                (RubricType.VOCABULARY, 0.2),
                (RubricType.LITERAL, 0.2),
                (RubricType.PREDICTION, 0.15),
                (RubricType.THEME_TONE, 0.05)
            ]
        else:
            weights = [
                (RubricType.INFERENTIAL, 0.3),
                (RubricType.THEME_TONE, 0.25),
                (RubricType.VOCABULARY, 0.2),
                (RubricType.PREDICTION, 0.15),
                (RubricType.LITERAL, 0.1)
            ]
        
        adjusted_weights = self._adjust_for_mastery(weights, profile)
        return adjusted_weights
    
    def _adjust_for_mastery(self, weights: List[Tuple[RubricType, float]], 
                           profile: ReaderProfile) -> List[Tuple[RubricType, float]]:
        if not profile.strengths:
            return weights
        
        adjusted = []
        for rubric_type, weight in weights:
            rubric_name = rubric_type.value
            if rubric_name in profile.strengths and profile.strengths[rubric_name] > 0.8:
                weight -= 0.05
            elif rubric_name in profile.weaknesses and profile.weaknesses[rubric_name] < 0.7:
                weight += 0.1
            adjusted.append((rubric_type, max(0.05, weight)))
        
        total = sum(w for _, w in adjusted)
        return [(r, w/total) for r, w in adjusted]
    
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
