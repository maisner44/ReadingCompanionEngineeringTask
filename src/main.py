import sys
import os
from datetime import datetime

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, src_path)

from src.domain.models.reader import ReaderProfile
from src.domain.models.book import Book
from src.domain.enums import RubricType
from src.infrastructure.llm.client import LLMClient
from src.infrastructure.apis.google_books import GoogleBooksClient
from src.infrastructure.apis.open_library import OpenLibraryClient
from src.infrastructure.apis.ocr_client import OCRClient
from src.infrastructure.database.repository import DatabaseRepository
from src.services.book_identification.identifier import BookIdentificationService
from src.services.book_identification.isbn_identifier import ISBNIdentifier
from src.services.book_identification.ocr_identifier import OCRIdentifier
from src.services.book_identification.fallback_identifier import FallbackIdentifier
from src.services.context.context_builder import ContextBuilder
from src.services.adaptation.strategy import AdaptationEngine
from src.services.adaptation.early_streak import EarlyStreakStrategy
from src.services.adaptation.mid_streak import MidStreakStrategy
from src.services.adaptation.long_streak import LongStreakStrategy
from src.services.rubrics.literal_comprehension import LiteralComprehensionRubric
from src.services.rubrics.inferential_thinking import InferentialThinkingRubric
from src.services.rubrics.vocabulary import VocabularyRubric
from src.services.rubrics.prediction import PredictionRubric
from src.services.question_generator import QuestionGenerator
from src.services.answer_evaluator import AnswerEvaluator
from src.application.memory_manager import MemoryManager
from src.application.session_orchestrator import ReadingCompanionSession
from src.config.settings import settings


def initialize_components():
    llm_client = LLMClient(
        provider=settings.LLM_PROVIDER,
        model=settings.LLM_MODEL,
        temperature=settings.LLM_TEMPERATURE,
        max_tokens=settings.LLM_MAX_TOKENS
    )
    
    google_books = GoogleBooksClient(settings.GOOGLE_BOOKS_API_KEY)
    open_library = OpenLibraryClient()
    ocr_client = OCRClient()
    
    book_identification = BookIdentificationService()
    book_identification.add_identifier(ISBNIdentifier(google_books))
    book_identification.add_identifier(OCRIdentifier(ocr_client, google_books))
    book_identification.add_identifier(FallbackIdentifier(llm_client))
    
    context_builder = ContextBuilder(google_books, llm_client)
    
    adaptation_engine = AdaptationEngine()
    adaptation_engine.register_strategy("early", EarlyStreakStrategy())
    adaptation_engine.register_strategy("mid", MidStreakStrategy())
    adaptation_engine.register_strategy("long", LongStreakStrategy())
    
    rubrics = {
        RubricType.LITERAL: LiteralComprehensionRubric(llm_client),
        RubricType.INFERENTIAL: InferentialThinkingRubric(llm_client),
        RubricType.VOCABULARY: VocabularyRubric(llm_client),
        RubricType.PREDICTION: PredictionRubric(llm_client)
    }
    
    question_generator = QuestionGenerator(rubrics)
    answer_evaluator = AnswerEvaluator(rubrics)
    
    repository = DatabaseRepository(settings.DATABASE_PATH)
    memory_manager = MemoryManager(repository)
    
    return {
        "book_identification": book_identification,
        "context_builder": context_builder,
        "adaptation_engine": adaptation_engine,
        "question_generator": question_generator,
        "answer_evaluator": answer_evaluator,
        "memory_manager": memory_manager
    }


def create_session(reader_id: str, components: dict) -> ReadingCompanionSession:
    return ReadingCompanionSession(
        reader_id=reader_id,
        book_identifier=components["book_identification"],
        context_builder=components["context_builder"],
        adaptation_engine=components["adaptation_engine"],
        question_generator=components["question_generator"],
        answer_evaluator=components["answer_evaluator"],
        memory_manager=components["memory_manager"]
    )


def setup_test_reader(reader_id: str, name: str, age: int, grade: int, 
                     streak: int, components: dict):
    repository = DatabaseRepository(settings.DATABASE_PATH)
    
    profile = ReaderProfile(
        reader_id=reader_id,
        name=name,
        age=age,
        grade_level=grade,
        current_streak=streak,
        longest_streak=streak,
        last_session_date=datetime.now() if streak > 0 else None
    )
    
    repository.save_reader_profile(profile)
    print(f"✓ Created reader profile: {name} (age {age}, streak {streak})")


def demo_session(reader_id: str, book_input: dict, pages: tuple, components: dict):
    print(f"\n{'='*60}")
    print(f"Starting session for reader: {reader_id}")
    print(f"{'='*60}")
    
    session = create_session(reader_id, components)
    
    result = session.start_session(book_input, pages)
    
    if result["success"]:
        print(f"\n✓ Session started successfully")
        print(f"  Session ID: {result['session_id']}")
        print(f"  Book: {result.get('book', {}).get('title', 'Unknown')}")
        print(f"  Context Confidence: {result.get('confidence', 0):.2f}")
        
        if result.get("needs_clarification"):
            print(f"\n⚠ Needs clarification:")
            for q in result.get("clarifying_questions", []):
                print(f"  - {q}")
        
        if result.get("question"):
            print(f"\n📝 Question:")
            print(f"  {result['question']['text']}")
            print(f"  Rubric: {result['question']['rubric_type']}")
            print(f"  Difficulty: {result['question']['difficulty']:.2f}")
            
            answer_text = "The main character learned to be brave."
            print(f"\n💬 Student Answer: {answer_text}")
            
            answer_result = session.process_answer(
                result['question']['question_id'],
                answer_text
            )
            
            if answer_result["success"]:
                print(f"\n✅ Feedback: {answer_result['feedback']}")
                print(f"   Score: {answer_result['score']:.2f}")
                
                if answer_result.get("next_question"):
                    print(f"\n📝 Next Question:")
                    print(f"  {answer_result['next_question']['text']}")
    else:
        print(f"\nError: {result.get('error')}")
    
    summary_result = session.end_session()
    if summary_result["success"]:
        summary = summary_result["summary"]
        print(f"\n{'='*60}")
        print(f"Session Summary:")
        print(f"  Questions asked: {summary.get('questions_asked', 0)}")
        print(f"  Questions answered: {summary.get('questions_answered', 0)}")
        print(f"  Average score: {summary.get('average_score', 0):.2f}")
        print(f"{'='*60}\n")


def main():
    print("Reading Companion - System Test\n")
    
    components = initialize_components()
    print("✓ All components initialized\n")
    
    setup_test_reader("gabe_001", "Gabe", 7, 2, 1, components)
    setup_test_reader("ben_001", "Ben", 11, 6, 5, components)
    setup_test_reader("sarah_001", "Sarah", 9, 4, 0, components)
    
    print("\n" + "="*60)
    print("Demo 1: Gabe (7 years old, early streak)")
    print("="*60)
    
    gabe_book = {
        "title": "Magic Tree House: Dinosaurs Before Dark",
        "author": "Mary Pope Osborne",
        "description": "Jack and Annie discover a magic tree house filled with books."
    }
    demo_session("gabe_001", gabe_book, (4, 8), components)
    
    print("\n" + "="*60)
    print("Demo 2: Ben (11 years old, mid streak)")
    print("="*60)
    
    ben_book = {
        "title": "Harry Potter and the Prisoner of Azkaban",
        "author": "J.K. Rowling",
        "description": "Harry returns to Hogwarts for his third year."
    }
    demo_session("ben_001", ben_book, (110, 120), components)
    
    print("\n✅ All demos completed successfully!")


if __name__ == "__main__":
    main()
