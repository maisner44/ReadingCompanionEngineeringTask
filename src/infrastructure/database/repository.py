import sqlite3
import json
import os
from datetime import datetime
from typing import Optional
from ...domain.models.reader import ReaderProfile
from ...domain.models.session import ReadingSession


class DatabaseRepository:
    def __init__(self, db_path: str = "reading_companion.db"):
        self.db_path = db_path
        self._initialize_database()
    
    def _initialize_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
        if os.path.exists(schema_path):
            with open(schema_path, 'r') as f:
                schema_sql = f.read()
                cursor.executescript(schema_sql)
        else:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS readers (
                    reader_id TEXT PRIMARY KEY,
                    name TEXT,
                    age INTEGER,
                    grade_level INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reading_sessions (
                    session_id TEXT PRIMARY KEY,
                    reader_id TEXT,
                    book_isbn TEXT,
                    book_title TEXT,
                    page_start INTEGER,
                    page_end INTEGER,
                    session_date DATE,
                    context_confidence REAL,
                    FOREIGN KEY (reader_id) REFERENCES readers(reader_id)
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS questions (
                    question_id TEXT PRIMARY KEY,
                    session_id TEXT,
                    rubric_type TEXT,
                    difficulty REAL,
                    question_text TEXT,
                    FOREIGN KEY (session_id) REFERENCES reading_sessions(session_id)
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS answers (
                    answer_id TEXT PRIMARY KEY,
                    question_id TEXT,
                    answer_text TEXT,
                    score REAL,
                    effort_score REAL,
                    evaluation_json TEXT,
                    FOREIGN KEY (question_id) REFERENCES questions(question_id)
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reader_progress (
                    reader_id TEXT,
                    rubric_type TEXT,
                    average_score REAL,
                    session_count INTEGER,
                    last_updated TIMESTAMP,
                    PRIMARY KEY (reader_id, rubric_type),
                    FOREIGN KEY (reader_id) REFERENCES readers(reader_id)
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS streak_tracking (
                    reader_id TEXT PRIMARY KEY,
                    current_streak INTEGER,
                    longest_streak INTEGER,
                last_session_date DATE,
                total_sessions INTEGER,
                strengths_json TEXT,
                weaknesses_json TEXT,
                FOREIGN KEY (reader_id) REFERENCES readers(reader_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def get_reader_profile(self, reader_id: str) -> Optional[ReaderProfile]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM readers WHERE reader_id = ?", (reader_id,))
        reader_row = cursor.fetchone()
        
        if not reader_row:
            conn.close()
            return None
        
        cursor.execute("SELECT * FROM streak_tracking WHERE reader_id = ?", (reader_id,))
        streak_row = cursor.fetchone()
        
        conn.close()
        
        strengths = {}
        weaknesses = {}
        current_streak = 0
        longest_streak = 0
        last_session_date = None
        total_sessions = 0
        
        if streak_row:
            current_streak = streak_row[1] or 0
            longest_streak = streak_row[2] or 0
            last_session_date = datetime.fromisoformat(streak_row[3]) if streak_row[3] else None
            total_sessions = streak_row[4] or 0
            
            if streak_row[5]:
                strengths = json.loads(streak_row[5])
            if streak_row[6]:
                weaknesses = json.loads(streak_row[6])
        
        return ReaderProfile(
            reader_id=reader_row[0],
            name=reader_row[1],
            age=reader_row[2],
            grade_level=reader_row[3],
            current_streak=current_streak,
            longest_streak=longest_streak,
            last_session_date=last_session_date,
            strengths=strengths,
            weaknesses=weaknesses,
            total_sessions=total_sessions
        )
    
    def save_reader_profile(self, profile: ReaderProfile) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO readers (reader_id, name, age, grade_level)
                VALUES (?, ?, ?, ?)
            """, (profile.reader_id, profile.name, profile.age, profile.grade_level))
            
            last_session = profile.last_session_date.isoformat() if profile.last_session_date else None
            
            cursor.execute("""
                INSERT OR REPLACE INTO streak_tracking 
                (reader_id, current_streak, longest_streak, last_session_date, total_sessions, strengths_json, weaknesses_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                profile.reader_id,
                profile.current_streak,
                profile.longest_streak,
                last_session,
                profile.total_sessions,
                json.dumps(profile.strengths),
                json.dumps(profile.weaknesses)
            ))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Database error: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def save_session(self, session: ReadingSession) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO reading_sessions 
                (session_id, reader_id, book_isbn, book_title, page_start, page_end, session_date, context_confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session.session_id,
                session.reader_id,
                session.book.isbn,
                session.book.title,
                session.page_range[0],
                session.page_range[1],
                session.timestamp.date().isoformat(),
                session.context_confidence
            ))
            
            for question in session.questions:
                cursor.execute("""
                    INSERT INTO questions (question_id, session_id, rubric_type, difficulty, question_text)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    question.question_id,
                    session.session_id,
                    question.rubric_type.value,
                    question.difficulty,
                    question.text
                ))
            
            for answer in session.answers:
                score = list(answer.scores.values())[0] if answer.scores else 0.0
                cursor.execute("""
                    INSERT INTO answers (answer_id, question_id, answer_text, score, effort_score, evaluation_json)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    answer.answer_id,
                    answer.question_id,
                    answer.text,
                    score,
                    answer.effort_level,
                    answer.evaluation
                ))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Database error: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
