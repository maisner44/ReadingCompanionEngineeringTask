import os
import requests
from typing import Optional, Dict, Any, Tuple


class GoogleBooksClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GOOGLE_BOOKS_API_KEY")
        self.base_url = "https://www.googleapis.com/books/v1/volumes"
    
    def get_book_by_isbn(self, isbn: str) -> Optional[Dict[str, Any]]:
        try:
            params = {"q": f"isbn:{isbn}"}
            if self.api_key:
                params["key"] = self.api_key
            
            response = requests.get(self.base_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("totalItems", 0) > 0:
                    return self._parse_book_data(data["items"][0])
        except Exception as e:
            print(f"Google Books API error: {e}")
        
        return None
    
    def search_by_title(self, title: str) -> Optional[Dict[str, Any]]:
        try:
            params = {"q": f"intitle:{title}"}
            if self.api_key:
                params["key"] = self.api_key
            
            response = requests.get(self.base_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("totalItems", 0) > 0:
                    return self._parse_book_data(data["items"][0])
        except Exception as e:
            print(f"Google Books API error: {e}")
        
        return None
    
    def get_summary(self, isbn: str) -> str:
        book_data = self.get_book_by_isbn(isbn)
        if book_data:
            return book_data.get("summary", "")
        return ""
    
    def get_page_count(self, isbn: str) -> Optional[int]:
        book_data = self.get_book_by_isbn(isbn)
        if book_data:
            return book_data.get("page_count")
        return None
    
    def get_page_content(self, isbn: str, pages: Tuple[int, int]) -> str:
        return ""
    
    def _parse_book_data(self, item: Dict[str, Any]) -> Dict[str, Any]:
        volume_info = item.get("volumeInfo", {})
        
        isbn_list = volume_info.get("industryIdentifiers", [])
        isbn = None
        for identifier in isbn_list:
            if identifier.get("type") in ["ISBN_13", "ISBN_10"]:
                isbn = identifier.get("identifier")
                break
        
        authors = volume_info.get("authors", [])
        author = authors[0] if authors else "Unknown"
        
        return {
            "isbn": isbn,
            "title": volume_info.get("title", ""),
            "author": author,
            "reading_level": self._estimate_reading_level(volume_info),
            "genres": volume_info.get("categories", []),
            "summary": volume_info.get("description", ""),
            "page_count": volume_info.get("pageCount")
        }
    
    def _estimate_reading_level(self, volume_info: Dict[str, Any]) -> float:
        maturity = volume_info.get("maturityRating", "NOT_MATURE")
        if maturity == "MATURE":
            return 8.0
        
        page_count = volume_info.get("pageCount", 0)
        if page_count < 50:
            return 2.0
        elif page_count < 100:
            return 3.5
        elif page_count < 200:
            return 5.0
        elif page_count < 300:
            return 6.5
        else:
            return 8.0
