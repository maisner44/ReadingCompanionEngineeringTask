from typing import Tuple, List
from ...domain.models.book import Book
from ...domain.models.session import ReadingContext
from ...infrastructure.apis.google_books import GoogleBooksClient
from ...infrastructure.llm.client import LLMClient
from .confidence_tracker import ConfidenceTracker


class ContextBuilder:
    def __init__(self, book_api: GoogleBooksClient, llm_client: LLMClient):
        self.book_api = book_api
        self.llm_client = llm_client
        self.confidence_tracker = ConfidenceTracker()
    
    def build_context(self, book: Book, pages: Tuple[int, int], 
                     confidence_threshold: float = 0.8) -> ReadingContext:
        context = ReadingContext(book=book, pages=pages)
        
        content = self._try_direct_content(book, pages)
        if content:
            context.content = content
            context.confidence = 0.95
            return context
        
        summary_context = self._try_summary_inference(book, pages)
        if summary_context:
            context.content = summary_context["content"]
            context.confidence = summary_context["confidence"]
            
            if context.confidence < confidence_threshold:
                context.clarification_needed = True
                context.clarifying_questions = self._generate_clarifying_questions(context)
            
            return context
        
        context.content = f"Reading pages {pages[0]}-{pages[1]} from {book.title}"
        context.confidence = 0.3
        context.clarification_needed = True
        context.clarifying_questions = self._generate_initial_questions(book, pages)
        
        return context
    
    def _try_direct_content(self, book: Book, pages: Tuple[int, int]) -> str:
        if not book.isbn:
            return ""
        
        page_content = self.book_api.get_page_content(book.isbn, pages)
        return page_content or ""
    
    def _try_summary_inference(self, book: Book, pages: Tuple[int, int]) -> dict:
        summary = book.content_summary or self.book_api.get_summary(book.isbn)
        if not summary:
            return {}
        
        page_count = book.page_count or self.book_api.get_page_count(book.isbn)
        if not page_count or page_count == 0:
            position = 0.5
        else:
            position = pages[0] / page_count
        
        prompt = self._build_inference_prompt(book, pages, summary, position)
        inferred_content = self.llm_client.generate(prompt)
        
        if inferred_content:
            has_content = False
            has_summary = True
            has_page_position = page_count is not None
            confidence = self.confidence_tracker.calculate_confidence(
                has_content, has_summary, has_page_position, 0
            )
            
            return {
                "content": inferred_content,
                "confidence": confidence
            }
        
        return {}
    
    def _build_inference_prompt(self, book: Book, pages: Tuple[int, int], 
                               summary: str, position: float) -> str:
        position_desc = "beginning" if position < 0.3 else "middle" if position < 0.7 else "end"
        
        return f"""Based on the book summary and position, infer what happens on pages {pages[0]}-{pages[1]}.

Book: {book.title} by {book.author}
Summary: {summary}
Position: {position_desc} of the book (page {pages[0]} of approximately {book.page_count or 'unknown'})

Provide a brief description of what likely happens in this section, focusing on:
- Key events or plot points
- Characters involved
- Setting or context

Keep it concise (2-3 sentences)."""
    
    def _generate_clarifying_questions(self, context: ReadingContext) -> List[str]:
        return [
            f"Can you tell me what happens in these pages of {context.book.title}?",
            "What characters appear in this section?",
            "Is there anything important that happens in these pages?"
        ]
    
    def _generate_initial_questions(self, book: Book, pages: Tuple[int, int]) -> List[str]:
        return [
            f"What is happening in pages {pages[0]}-{pages[1]} of {book.title}?",
            "Can you describe the main events in this section?",
            "Who are the main characters in these pages?"
        ]
    
    def refine_context(self, context: ReadingContext, user_input: str) -> ReadingContext:
        if not context.content:
            context.content = user_input
        else:
            context.content += f"\n\nAdditional context: {user_input}"
        
        has_content = len(context.content) > 100
        has_summary = bool(context.book.content_summary)
        has_page_position = context.book.page_count is not None
        clarification_count = len(context.clarifying_questions)
        
        context.confidence = self.confidence_tracker.calculate_confidence(
            has_content, has_summary, has_page_position, clarification_count
        )
        
        if context.confidence >= 0.8:
            context.clarification_needed = False
            context.clarifying_questions = []
        
        return context
