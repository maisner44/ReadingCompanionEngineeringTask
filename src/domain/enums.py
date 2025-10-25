from enum import Enum


class RubricType(str, Enum):
    LITERAL = "literal_comprehension"
    INFERENTIAL = "inferential_thinking"
    VOCABULARY = "vocabulary"
    PREDICTION = "prediction"
    THEME_TONE = "theme_tone"
    SELF_CONNECTION = "self_connection"


class ContextConfidenceLevel(str, Enum):
    CONFIDENT = "confident"
    PARTIAL = "partial"
    UNCERTAIN = "uncertain"
    BUILDING = "building"


class StreakPhase(str, Enum):
    EARLY = "early"
    MID = "mid"
    LONG = "long"
    BROKEN = "broken"
