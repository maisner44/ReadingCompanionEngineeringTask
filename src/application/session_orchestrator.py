from typing import Dict, Any, Tuple, Optional, List
import uuid
from ..domain.models.book import Book
from ..domain.models.reader import ReaderProfile
from ..domain.models.session import ReadingSession, ReadingContext
from ..domain.models.question import Question, Answer
from ..services.book_identification.identifier import BookIdentificationService
from ..services.context.context_builder import ContextBuilder
from ..services.adaptation.strategy import AdaptationEngine
from ..services.question_generator import QuestionGenerator
from ..services.answer_evaluator import AnswerEvaluator
from .memory_manager import MemoryManager


class ReadingCompanionSession:
    def __init__(
        self,
        reader_id: str,
        book_identifier: BookIdentificationService,
        context_builder: ContextBuilder,
        adaptation_engine: AdaptationEngine,
        question_generator: QuestionGenerator,
        answer_evaluator: AnswerEvaluator,
        memory_manager: MemoryManager
    ):
        self.reader_id = reader_id
        self.book_identifier = book_identifier
        self.context_builder = context_builder
        self.adaptation_engine = adaptation_engine
        self.question_generator = question_generator
        self.answer_evaluator = answer_evaluator
        self.memory_manager = memory_manager
        
        self.current_session: Optional[ReadingSession] = None
        self.reader_profile: Optional[ReaderProfile] = None
        self.current_question: Optional[Question] = None
    
    def start_session(self, book_input: Dict[str, Any], pages: Tuple[int, int]) -> Dict[str, Any]:
        self.reader_profile = self.memory_manager.load_reader_profile(self.reader_id)
        
        if not self.reader_profile:
            return {
                "success": False,
                "error": "Reader profile not found"
            }
        
        book = self.book_identifier.identify_book(book_input)
        
        if not book:
            return {
                "success": False,
                "error": "Unable to identify book",
                "needs_clarification": True,
                "clarifying_questions": [
                    "Can you tell me the title of the book?",
                    "Who is the author?",
                    "Can you describe what the book is about?"
                ]
            }
        
        context = self.context_builder.build_context(book, pages)
        
        self.current_session = ReadingSession(
            session_id=str(uuid.uuid4()),
            reader_id=self.reader_id,
            book=book,
            page_range=pages,
            context=context,
            context_confidence=context.confidence
        )
        
        if context.clarification_needed:
            return {
                "success": True,
                "session_id": self.current_session.session_id,
                "book": book.dict(),
                "confidence": context.confidence,
                "needs_clarification": True,
                "clarifying_questions": context.clarifying_questions
            }
        
        question = self._generate_next_question()
        
        return {
            "success": True,
            "session_id": self.current_session.session_id,
            "book": book.dict(),
            "confidence": context.confidence,
            "question": question.dict() if question else None
        }
    
    def provide_clarification(self, clarification: str) -> Dict[str, Any]:
        if not self.current_session or not self.current_session.context:
            return {
                "success": False,
                "error": "No active session"
            }
        
        updated_context = self.context_builder.refine_context(
            self.current_session.context,
            clarification
        )
        
        self.current_session.context = updated_context
        self.current_session.context_confidence = updated_context.confidence
        
        if updated_context.clarification_needed:
            return {
                "success": True,
                "confidence": updated_context.confidence,
                "needs_clarification": True,
                "clarifying_questions": updated_context.clarifying_questions
            }
        
        question = self._generate_next_question()
        
        return {
            "success": True,
            "confidence": updated_context.confidence,
            "question": question.dict() if question else None
        }
    
    def process_answer(self, question_id: str, answer_text: str) -> Dict[str, Any]:
        if not self.current_session or not self.reader_profile:
            return {
                "success": False,
                "error": "No active session"
            }
        
        question = self._find_question(question_id)
        if not question:
            return {
                "success": False,
                "error": "Question not found"
            }
        
        answer = Answer(
            answer_id=str(uuid.uuid4()),
            question_id=question_id,
            text=answer_text
        )
        
        evaluation = self.answer_evaluator.evaluate(question, answer)
        
        answer.scores = {question.rubric_type.value: evaluation.score}
        answer.effort_level = evaluation.effort
        answer.evaluation = evaluation.reasoning
        
        self.current_session.answers.append(answer)
        
        self.memory_manager.update_reader_progress(
            self.reader_id,
            question.rubric_type,
            evaluation.score
        )
        
        next_question = self._generate_next_question()
        
        return {
            "success": True,
            "feedback": evaluation.feedback,
            "score": evaluation.score,
            "next_question": next_question.dict() if next_question else None,
            "session_complete": next_question is None
        }
    
    def end_session(self) -> Dict[str, Any]:
        if not self.current_session:
            return {
                "success": False,
                "error": "No active session"
            }
        
        self.memory_manager.save_session(self.current_session)
        self.memory_manager.update_streak(self.reader_id)
        
        summary = self._generate_session_summary()
        
        self.current_session = None
        self.current_question = None
        
        return {
            "success": True,
            "summary": summary
        }
    
    def _generate_next_question(self) -> Optional[Question]:
        if not self.current_session or not self.reader_profile or not self.current_session.context:
            return None
        
        if len(self.current_session.questions) >= 3:
            return None
        
        strategy = self.adaptation_engine.get_strategy_for_profile(self.reader_profile)
        rubrics = strategy.select_rubrics(self.reader_profile)
        difficulty = strategy.calculate_difficulty(self.reader_profile)
        
        question = self.question_generator.generate(
            self.current_session.context,
            rubrics,
            difficulty,
            self.reader_profile.age
        )
        
        if question:
            self.current_session.questions.append(question)
            self.current_question = question
        
        return question
    
    def _find_question(self, question_id: str) -> Optional[Question]:
        if not self.current_session:
            return None
        
        for question in self.current_session.questions:
            if question.question_id == question_id:
                return question
        
        return None
    
    def _generate_session_summary(self) -> Dict[str, Any]:
        if not self.current_session:
            return {}
        
        total_questions = len(self.current_session.questions)
        total_answers = len(self.current_session.answers)
        
        if total_answers == 0:
            avg_score = 0.0
        else:
            total_score = sum(
                sum(answer.scores.values()) 
                for answer in self.current_session.answers
            )
            avg_score = total_score / total_answers
        
        return {
            "session_id": self.current_session.session_id,
            "book_title": self.current_session.book.title,
            "pages": f"{self.current_session.page_range[0]}-{self.current_session.page_range[1]}",
            "questions_asked": total_questions,
            "questions_answered": total_answers,
            "average_score": round(avg_score, 2),
            "confidence": self.current_session.context_confidence
        }
