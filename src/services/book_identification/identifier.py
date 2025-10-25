from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from ...domain.models.book import Book


class BookIdentifier(ABC):
    @abstractmethod
    def identify(self, input_data: Dict[str, Any]) -> Optional[Book]:
        pass
    
    @abstractmethod
    def can_handle(self, input_data: Dict[str, Any]) -> bool:
        pass


class BookIdentificationService:
    def __init__(self):
        self.identifiers: list[BookIdentifier] = []
    
    def add_identifier(self, identifier: BookIdentifier):
        self.identifiers.append(identifier)
    
    def identify_book(self, input_data: Dict[str, Any]) -> Optional[Book]:
        for identifier in self.identifiers:
            if identifier.can_handle(input_data):
                book = identifier.identify(input_data)
                if book:
                    return book
        return None
