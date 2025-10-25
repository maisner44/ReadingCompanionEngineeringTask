from typing import List
import uuid
from .base_rubric import ReadingRubric
from ...domain.models.session import ReadingContext
from ...domain.models.question import Question, Answer, RubricScore
from ...domain.enums import RubricType
from ...infrastructure.llm.client import LLMClient
from ...infrastructure.llm.prompts import QuestionPrompts, EvaluationPrompts


class InferentialThinkingRubric(ReadingRubric):
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    @property
    def rubric_type(self) -> RubricType:
        return RubricType.INFERENTIAL
    
    @property
    def name(self) -> str:
        return "Inferential Thinking"
    
    @property
    def description(self) -> str:
        return "Understanding why things happen, character motivation, and implicit meanings"
    
    def generate_questions(self, context: ReadingContext, 
                          difficulty: float, reader_age: int) -> List[Question]:
        prompt = QuestionPrompts.inferential_thinking(
            context, difficulty, reader_age
        )
        
        response = self.llm_client.generate(prompt)
        if not response:
            return []
        
        question = Question(
            question_id=str(uuid.uuid4()),
            rubric_type=self.rubric_type,
            difficulty=difficulty,
            text=response.strip(),
            context=context.content
        )
        
        return [question]
    
    def evaluate_answer(self, question: Question, answer: Answer) -> RubricScore:
        prompt = EvaluationPrompts.evaluate_inferential_thinking(
            question, answer
        )
        
        response = self.llm_client.generate(prompt)
        return self._parse_evaluation(response)
    
    def _parse_evaluation(self, response: str) -> RubricScore:
        import json
        try:
            data = json.loads(response)
            return RubricScore(
                score=data.get("score", 0.5),
                correctness=data.get("correctness", 0.5),
                completeness=data.get("completeness", 0.5),
                insight=data.get("insight", 0.5),
                effort=data.get("effort", 0.5),
                reasoning=data.get("reasoning", ""),
                feedback=data.get("feedback", "")
            )
        except (json.JSONDecodeError, KeyError):
            return RubricScore(
                score=0.5,
                correctness=0.5,
                completeness=0.5,
                insight=0.5,
                effort=0.5,
                reasoning="Unable to parse evaluation",
                feedback="Great thinking!"
            )
