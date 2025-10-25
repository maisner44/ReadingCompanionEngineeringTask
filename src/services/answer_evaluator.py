from ..domain.models.question import Question, Answer, RubricScore
from ..domain.enums import RubricType
from .rubrics.base_rubric import ReadingRubric


class AnswerEvaluator:
    def __init__(self, rubrics: dict[RubricType, ReadingRubric]):
        self.rubrics = rubrics
    
    def evaluate(self, question: Question, answer: Answer) -> RubricScore:
        rubric = self.rubrics.get(question.rubric_type)
        
        if not rubric:
            return RubricScore(
                score=0.5,
                correctness=0.5,
                completeness=0.5,
                insight=0.5,
                effort=0.5,
                reasoning="Rubric not found",
                feedback="Thank you for your answer!"
            )
        
        return rubric.evaluate_answer(question, answer)
