from typing import Optional


class OCRClient:
    def __init__(self, provider: str = "tesseract"):
        self.provider = provider
    
    def extract_text(self, image_path: Optional[str] = None, 
                    image_data: Optional[bytes] = None) -> str:
        if self.provider == "tesseract":
            return self._extract_with_tesseract(image_path, image_data)
        elif self.provider == "google_vision":
            return self._extract_with_google_vision(image_path, image_data)
        
        return ""
    
    def _extract_with_tesseract(self, image_path: Optional[str], 
                                image_data: Optional[bytes]) -> str:
        try:
            import pytesseract
            from PIL import Image
            
            if image_path:
                image = Image.open(image_path)
            elif image_data:
                from io import BytesIO
                image = Image.open(BytesIO(image_data))
            else:
                return ""
            
            text = pytesseract.image_to_string(image)
            return text.strip()
        except ImportError:
            print("Tesseract not available, using mock OCR")
            return self._mock_ocr()
        except Exception as e:
            print(f"OCR error: {e}")
            return ""
    
    def _extract_with_google_vision(self, image_path: Optional[str], 
                                   image_data: Optional[bytes]) -> str:
        try:
            from google.cloud import vision
            import os
            
            client = vision.ImageAnnotatorClient()
            
            if image_path:
                with open(image_path, 'rb') as f:
                    content = f.read()
            elif image_data:
                content = image_data
            else:
                return ""
            
            image = vision.Image(content=content)
            response = client.text_detection(image=image)
            
            if response.text_annotations:
                return response.text_annotations[0].description
        except ImportError:
            print("Google Vision not available, using mock OCR")
            return self._mock_ocr()
        except Exception as e:
            print(f"Google Vision error: {e}")
            return ""
        
        return ""
    
    def _mock_ocr(self) -> str:
        return "Mock Book Title\nBy Author Name\nISBN: 9781234567890"
