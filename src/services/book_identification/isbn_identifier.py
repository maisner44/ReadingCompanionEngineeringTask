from typing import Optional, Dict, Any
from .identifier import BookIdentifier
from ...domain.models.book import Book
from ...infrastructure.apis.google_books import GoogleBooksClient


class ISBNIdentifier(BookIdentifier):
    def __init__(self, google_books_client: GoogleBooksClient):
        self.google_books_client = google_books_client
    
    def can_handle(self, input_data: Dict[str, Any]) -> bool:
        return "isbn" in input_data and input_data["isbn"]
    
    def identify(self, input_data: Dict[str, Any]) -> Optional[Book]:
        isbn = input_data.get("isbn")
        if not isbn:
            return None
        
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
        return None
