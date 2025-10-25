from typing import Optional, List, Tuple
import random
from ...domain.models.session import ReadingContext
from ...domain.models.question import Question
from ...domain.enums import RubricType
from ...services.rubrics.base_rubric import ReadingRubric
from ...services.rubrics.literal_comprehension import LiteralComprehensionRubric
from ...services.rubrics.inferential_thinking import InferentialThinkingRubric
from ...services.rubrics.vocabulary import VocabularyRubric
from ...services.rubrics.prediction import PredictionRubric


class QuestionGenerator:
    def __init__(self, rubrics: dict[RubricType, ReadingRubric]):
        self.rubrics = rubrics
    
    def generate(
        self,
        context: ReadingContext,
        rubric_weights: List[Tuple[RubricType, float]],
        difficulty: float,
        reader_age: int
    ) -> Optional[Question]:
        if not rubric_weights:
            return None
        
        selected_rubric_type = self._select_rubric(rubric_weights)
        
        rubric = self.rubrics.get(selected_rubric_type)
        if not rubric:
            return None
        
        questions = rubric.generate_questions(context, difficulty, reader_age)
        
        if questions:
            return questions[0]
        
        return None
    
    def _select_rubric(self, rubric_weights: List[Tuple[RubricType, float]]) -> RubricType:
        rubric_types = [rt for rt, _ in rubric_weights]
        weights = [w for _, w in rubric_weights]
        
        return random.choices(rubric_types, weights=weights, k=1)[0]
