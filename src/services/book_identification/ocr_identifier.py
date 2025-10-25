from typing import Optional, Dict, Any
from .identifier import BookIdentifier
from ...domain.models.book import Book
from ...infrastructure.apis.ocr_client import OCRClient
from ...infrastructure.apis.google_books import GoogleBooksClient


class OCRIdentifier(BookIdentifier):
    def __init__(self, ocr_client: OCRClient, google_books_client: GoogleBooksClient):
        self.ocr_client = ocr_client
        self.google_books_client = google_books_client
    
    def can_handle(self, input_data: Dict[str, Any]) -> bool:
        return "image_path" in input_data or "image_data" in input_data
    
    def identify(self, input_data: Dict[str, Any]) -> Optional[Book]:
        image_path = input_data.get("image_path")
        image_data = input_data.get("image_data")
        
        if not image_path and not image_data:
            return None
        
        extracted_text = self.ocr_client.extract_text(image_path, image_data)
        if not extracted_text:
            return None
        
        isbn = self._extract_isbn(extracted_text)
        if isbn:
            book_data = self.google_books_client.get_book_by_isbn(isbn)
            if book_data:
                return Book(
                    isbn=isbn,
                    title=book_data.get("title", ""),
                    author=book_data.get("author", "Unknown"),
                    reading_level=book_data.get("reading_level", 5.0),
                    genres=book_data.get("genres", []),
                    content_summary=book_data.get("summary", ""),
                    page_count=book_data.get("page_count")
                )
        
        title = self._extract_title(extracted_text)
        if title:
            book_data = self.google_books_client.search_by_title(title)
            if book_data:
                return Book(
                    isbn=book_data.get("isbn"),
                    title=book_data.get("title", title),
                    author=book_data.get("author", "Unknown"),
                    reading_level=book_data.get("reading_level", 5.0),
                    genres=book_data.get("genres", []),
                    content_summary=book_data.get("summary", ""),
                    page_count=book_data.get("page_count")
                )
        
        return None
    
    def _extract_isbn(self, text: str) -> Optional[str]:
        import re
        isbn_pattern = r'(?:ISBN[-]?(?:13|10)?[:]?\s*)?(\d{1,5}[-]?\d{1,7}[-]?\d{1,7}[-]?[\dX])'
        match = re.search(isbn_pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).replace("-", "")
        return None
    
    def _extract_title(self, text: str) -> Optional[str]:
        lines = text.strip().split("\n")
        if lines:
            return lines[0].strip()
        return None
