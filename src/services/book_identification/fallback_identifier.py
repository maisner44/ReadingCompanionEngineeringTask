from typing import Optional, Dict, Any
from .identifier import BookIdentifier
from ...domain.models.book import Book
from ...infrastructure.llm.client import LLMClient


class FallbackIdentifier(BookIdentifier):
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    def can_handle(self, input_data: Dict[str, Any]) -> bool:
        return True
    
    def identify(self, input_data: Dict[str, Any]) -> Optional[Book]:
        description = input_data.get("description", "")
        title = input_data.get("title", "")
        author = input_data.get("author", "")
        
        if not description and not title:
            return None
        
        prompt = self._build_fallback_prompt(title, author, description)
        response = self.llm_client.generate(prompt)
        
        if response:
            book_info = self._parse_llm_response(response)
            return Book(
                isbn=None,
                title=book_info.get("title", title or "Unknown Book"),
                author=book_info.get("author", author or "Unknown"),
                reading_level=book_info.get("reading_level", 5.0),
                genres=book_info.get("genres", []),
                content_summary=book_info.get("summary", description)
            )
        
        return None
    
    def _build_fallback_prompt(self, title: str, author: str, description: str) -> str:
        prompt = "Based on the following information, provide book details:\n"
        if title:
            prompt += f"Title: {title}\n"
        if author:
            prompt += f"Author: {author}\n"
        if description:
            prompt += f"Description: {description}\n"
        
        prompt += "\nProvide the following in JSON format:\n"
        prompt += "- title\n- author\n- reading_level (1-10)\n- genres (list)\n- summary"
        
        return prompt
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        import json
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {}
