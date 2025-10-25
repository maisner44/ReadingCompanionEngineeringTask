from abc import ABC, abstractmethod
from typing import List
from ...domain.models.session import ReadingContext
from ...domain.models.question import Question, Answer, RubricScore
from ...domain.enums import RubricType


class ReadingRubric(ABC):
    @property
    @abstractmethod
    def rubric_type(self) -> RubricType:
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        pass
    
    @abstractmethod
    def generate_questions(self, context: ReadingContext, 
                          difficulty: float, reader_age: int) -> List[Question]:
        pass
    
    @abstractmethod
    def evaluate_answer(self, question: Question, answer: Answer) -> RubricScore:
        pass
