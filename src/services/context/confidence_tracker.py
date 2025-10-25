from ...domain.enums import ContextConfidenceLevel


class ConfidenceTracker:
    def __init__(self):
        self.confidence_threshold_confident = 0.8
        self.confidence_threshold_partial = 0.5
    
    def get_confidence_level(self, confidence: float) -> ContextConfidenceLevel:
        if confidence >= self.confidence_threshold_confident:
            return ContextConfidenceLevel.CONFIDENT
        elif confidence >= self.confidence_threshold_partial:
            return ContextConfidenceLevel.PARTIAL
        elif confidence > 0.0:
            return ContextConfidenceLevel.UNCERTAIN
        else:
            return ContextConfidenceLevel.BUILDING
    
    def calculate_confidence(self, has_content: bool, has_summary: bool, 
                           has_page_position: bool, clarification_count: int) -> float:
        confidence = 0.0
        
        if has_content:
            confidence = 0.95
        elif has_summary and has_page_position:
            confidence = 0.6
        elif has_summary:
            confidence = 0.4
        else:
            confidence = 0.2
        
        confidence -= clarification_count * 0.05
        
        return max(0.0, min(1.0, confidence))
