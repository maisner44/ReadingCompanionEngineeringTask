from ...domain.models.session import ReadingContext
from ...domain.models.question import Question, Answer


class QuestionPrompts:
    @staticmethod
    def literal_comprehension(context: ReadingContext, difficulty: float, reader_age: int) -> str:
        return f"""You are a reading tutor working with a {reader_age}-year-old reader.

Book: {context.book.title}
Pages: {context.pages[0]}-{context.pages[1]}
Context: {context.content}

Generate a literal comprehension question at difficulty level {difficulty:.2f} (0=easy, 1=hard).

Requirements:
- Ask about specific facts, events, or characters from the text
- Sound natural, not formulaic
- Appropriate for age {reader_age}
- Single, clear question
- Focus on recall of explicit information

Question:"""
    
    @staticmethod
    def inferential_thinking(context: ReadingContext, difficulty: float, reader_age: int) -> str:
        return f"""You are a reading tutor working with a {reader_age}-year-old reader.

Book: {context.book.title}
Pages: {context.pages[0]}-{context.pages[1]}
Context: {context.content}

Generate an inferential thinking question at difficulty level {difficulty:.2f} (0=easy, 1=hard).

Requirements:
- Ask why something happened or why a character acted a certain way
- Sound natural, not formulaic
- Appropriate for age {reader_age}
- Single, clear question
- Focus on understanding implicit meanings and motivations

Question:"""
    
    @staticmethod
    def vocabulary(context: ReadingContext, difficulty: float, reader_age: int) -> str:
        return f"""You are a reading tutor working with a {reader_age}-year-old reader.

Book: {context.book.title}
Pages: {context.pages[0]}-{context.pages[1]}
Context: {context.content}

Generate a vocabulary question at difficulty level {difficulty:.2f} (0=easy, 1=hard).

Requirements:
- Ask about a word's meaning or usage in context
- Sound natural, not formulaic
- Appropriate for age {reader_age}
- Single, clear question
- Focus on word understanding and context clues

Question:"""
    
    @staticmethod
    def prediction(context: ReadingContext, difficulty: float, reader_age: int) -> str:
        return f"""You are a reading tutor working with a {reader_age}-year-old reader.

Book: {context.book.title}
Pages: {context.pages[0]}-{context.pages[1]}
Context: {context.content}

Generate a prediction question at difficulty level {difficulty:.2f} (0=easy, 1=hard).

Requirements:
- Ask what they think will happen next
- Sound natural, not formulaic
- Appropriate for age {reader_age}
- Single, clear question
- Focus on using context to anticipate future events

Question:"""


class EvaluationPrompts:
    @staticmethod
    def evaluate_literal_comprehension(question: Question, answer: Answer) -> str:
        return f"""Question: {question.text}
Student Answer: {answer.text}
Rubric: Literal Comprehension

Evaluate the answer on a scale of 0.0-1.0 for:
1. Correctness (does the answer match the facts from the text?)
2. Completeness (did they fully address the question?)
3. Insight (did they provide relevant details?)
4. Effort (length, detail, thoughtfulness)

Output JSON:
{{
    "score": 0.0-1.0,
    "correctness": 0.0-1.0,
    "completeness": 0.0-1.0,
    "insight": 0.0-1.0,
    "effort": 0.0-1.0,
    "reasoning": "brief explanation",
    "feedback": "encouraging feedback for student"
}}"""
    
    @staticmethod
    def evaluate_inferential_thinking(question: Question, answer: Answer) -> str:
        return f"""Question: {question.text}
Student Answer: {answer.text}
Rubric: Inferential Thinking

Evaluate the answer on a scale of 0.0-1.0 for:
1. Correctness (is the reasoning sound?)
2. Completeness (did they explain their thinking?)
3. Insight (did they show deeper understanding?)
4. Effort (length, detail, thoughtfulness)

Output JSON:
{{
    "score": 0.0-1.0,
    "correctness": 0.0-1.0,
    "completeness": 0.0-1.0,
    "insight": 0.0-1.0,
    "effort": 0.0-1.0,
    "reasoning": "brief explanation",
    "feedback": "encouraging feedback for student"
}}"""
    
    @staticmethod
    def evaluate_vocabulary(question: Question, answer: Answer) -> str:
        return f"""Question: {question.text}
Student Answer: {answer.text}
Rubric: Vocabulary

Evaluate the answer on a scale of 0.0-1.0 for:
1. Correctness (is the definition or usage accurate?)
2. Completeness (did they fully explain the word?)
3. Insight (did they use context clues?)
4. Effort (length, detail, thoughtfulness)

Output JSON:
{{
    "score": 0.0-1.0,
    "correctness": 0.0-1.0,
    "completeness": 0.0-1.0,
    "insight": 0.0-1.0,
    "effort": 0.0-1.0,
    "reasoning": "brief explanation",
    "feedback": "encouraging feedback for student"
}}"""
    
    @staticmethod
    def evaluate_prediction(question: Question, answer: Answer) -> str:
        return f"""Question: {question.text}
Student Answer: {answer.text}
Rubric: Prediction

Evaluate the answer on a scale of 0.0-1.0 for:
1. Correctness (is the prediction plausible based on context?)
2. Completeness (did they explain their reasoning?)
3. Insight (did they use textual evidence?)
4. Effort (length, detail, thoughtfulness)

Output JSON:
{{
    "score": 0.0-1.0,
    "correctness": 0.0-1.0,
    "completeness": 0.0-1.0,
    "insight": 0.0-1.0,
    "effort": 0.0-1.0,
    "reasoning": "brief explanation",
    "feedback": "encouraging feedback for student"
}}"""
