import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

import unittest
from src.domain.models.book import Book
from src.domain.models.reader import ReaderProfile
from src.domain.models.question import Question, Answer, RubricScore
from src.domain.enums import RubricType


class TestDomainModels(unittest.TestCase):
    def test_book_creation(self):
        book = Book(
            isbn="9780679824114",
            title="Magic Tree House",
            author="Mary Pope Osborne",
            reading_level=2.5,
            genres=["Children's", "Adventure"],
            content_summary="A story about a magic tree house"
        )
        
        self.assertEqual(book.isbn, "9780679824114")
        self.assertEqual(book.title, "Magic Tree House")
        self.assertEqual(book.reading_level, 2.5)
    
    def test_reader_profile_creation(self):
        profile = ReaderProfile(
            reader_id="test_001",
            name="Test Reader",
            age=8,
            grade_level=3,
            current_streak=5
        )
        
        self.assertEqual(profile.reader_id, "test_001")
        self.assertEqual(profile.age, 8)
        self.assertEqual(profile.current_streak, 5)
    
    def test_question_creation(self):
        question = Question(
            question_id="q1",
            rubric_type=RubricType.LITERAL,
            difficulty=0.5,
            text="What happened in the story?",
            context="Test context"
        )
        
        self.assertEqual(question.rubric_type, RubricType.LITERAL)
        self.assertEqual(question.difficulty, 0.5)
    
    def test_answer_creation(self):
        answer = Answer(
            answer_id="a1",
            question_id="q1",
            text="The character went on an adventure"
        )
        
        self.assertEqual(answer.question_id, "q1")
        self.assertIsInstance(answer.scores, dict)
    
    def test_rubric_score_creation(self):
        score = RubricScore(
            score=0.8,
            correctness=0.9,
            completeness=0.7,
            insight=0.8,
            effort=0.85,
            reasoning="Good answer",
            feedback="Great job!"
        )
        
        self.assertEqual(score.score, 0.8)
        self.assertEqual(score.feedback, "Great job!")


if __name__ == '__main__':
    unittest.main()
