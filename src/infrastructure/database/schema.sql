CREATE TABLE IF NOT EXISTS readers (
    reader_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    grade_level INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reading_sessions (
    session_id TEXT PRIMARY KEY,
    reader_id TEXT NOT NULL,
    book_isbn TEXT,
    book_title TEXT NOT NULL,
    page_start INTEGER NOT NULL,
    page_end INTEGER NOT NULL,
    session_date DATE NOT NULL,
    context_confidence REAL,
    FOREIGN KEY (reader_id) REFERENCES readers(reader_id)
);

CREATE TABLE IF NOT EXISTS questions (
    question_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    rubric_type TEXT NOT NULL,
    difficulty REAL NOT NULL,
    question_text TEXT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES reading_sessions(session_id)
);

CREATE TABLE IF NOT EXISTS answers (
    answer_id TEXT PRIMARY KEY,
    question_id TEXT NOT NULL,
    answer_text TEXT NOT NULL,
    score REAL NOT NULL,
    effort_score REAL,
    evaluation_json TEXT,
    FOREIGN KEY (question_id) REFERENCES questions(question_id)
);

CREATE TABLE IF NOT EXISTS reader_progress (
    reader_id TEXT NOT NULL,
    rubric_type TEXT NOT NULL,
    average_score REAL NOT NULL,
    session_count INTEGER NOT NULL,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (reader_id, rubric_type),
    FOREIGN KEY (reader_id) REFERENCES readers(reader_id)
);

CREATE TABLE IF NOT EXISTS streak_tracking (
    reader_id TEXT PRIMARY KEY,
    current_streak INTEGER NOT NULL DEFAULT 0,
    longest_streak INTEGER NOT NULL DEFAULT 0,
    last_session_date DATE,
    total_sessions INTEGER NOT NULL DEFAULT 0,
    strengths_json TEXT,
    weaknesses_json TEXT,
    FOREIGN KEY (reader_id) REFERENCES readers(reader_id)
);

CREATE INDEX IF NOT EXISTS idx_sessions_reader ON reading_sessions(reader_id);
CREATE INDEX IF NOT EXISTS idx_sessions_date ON reading_sessions(session_date);
CREATE INDEX IF NOT EXISTS idx_questions_session ON questions(session_id);
CREATE INDEX IF NOT EXISTS idx_answers_question ON answers(question_id);
CREATE INDEX IF NOT EXISTS idx_progress_reader ON reader_progress(reader_id);
