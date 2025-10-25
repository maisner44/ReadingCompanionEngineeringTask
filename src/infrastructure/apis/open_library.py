import os
import requests
from typing import Optional, Dict, Any


class OpenLibraryClient:
    def __init__(self):
        self.base_url = "https://openlibrary.org"
    
    def get_book_by_isbn(self, isbn: str) -> Optional[Dict[str, Any]]:
        try:
            url = f"{self.base_url}/isbn/{isbn}.json"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_book_data(data, isbn)
        except Exception as e:
            print(f"Open Library API error: {e}")
        
        return None
    
    def search_by_title(self, title: str) -> Optional[Dict[str, Any]]:
        try:
            url = f"{self.base_url}/search.json"
            params = {"title": title, "limit": 1}
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("docs"):
                    return self._parse_search_result(data["docs"][0])
        except Exception as e:
            print(f"Open Library API error: {e}")
        
        return None
    
    def _parse_book_data(self, data: Dict[str, Any], isbn: str) -> Dict[str, Any]:
        authors = data.get("authors", [])
        author_name = "Unknown"
        if authors:
            author_key = authors[0].get("key", "")
            author_name = self._get_author_name(author_key)
        
        return {
            "isbn": isbn,
            "title": data.get("title", ""),
            "author": author_name,
            "reading_level": 5.0,
            "genres": data.get("subjects", [])[:3],
            "summary": "",
            "page_count": data.get("number_of_pages")
        }
    
    def _parse_search_result(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        isbn_list = doc.get("isbn", [])
        isbn = isbn_list[0] if isbn_list else None
        
        authors = doc.get("author_name", [])
        author = authors[0] if authors else "Unknown"
        
        return {
            "isbn": isbn,
            "title": doc.get("title", ""),
            "author": author,
            "reading_level": 5.0,
            "genres": doc.get("subject", [])[:3],
            "summary": "",
            "page_count": doc.get("number_of_pages_median")
        }
    
    def _get_author_name(self, author_key: str) -> str:
        try:
            url = f"{self.base_url}{author_key}.json"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data.get("name", "Unknown")
        except Exception:
            pass
        return "Unknown"
