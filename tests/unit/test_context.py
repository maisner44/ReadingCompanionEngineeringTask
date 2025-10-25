import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

import unittest
from src.services.context.confidence_tracker import ConfidenceTracker
from src.domain.enums import ContextConfidenceLevel


class TestContextBuilder(unittest.TestCase):
    def setUp(self):
        self.tracker = ConfidenceTracker()
    
    def test_confident_level(self):
        level = self.tracker.get_confidence_level(0.85)
        self.assertEqual(level, ContextConfidenceLevel.CONFIDENT)
    
    def test_partial_level(self):
        level = self.tracker.get_confidence_level(0.65)
        self.assertEqual(level, ContextConfidenceLevel.PARTIAL)
    
    def test_uncertain_level(self):
        level = self.tracker.get_confidence_level(0.35)
        self.assertEqual(level, ContextConfidenceLevel.UNCERTAIN)
    
    def test_building_level(self):
        level = self.tracker.get_confidence_level(0.0)
        self.assertEqual(level, ContextConfidenceLevel.BUILDING)
    
    def test_confidence_with_content(self):
        confidence = self.tracker.calculate_confidence(
            has_content=True,
            has_summary=True,
            has_page_position=True,
            clarification_count=0
        )
        self.assertAlmostEqual(confidence, 0.95, places=2)
    
    def test_confidence_with_summary_only(self):
        confidence = self.tracker.calculate_confidence(
            has_content=False,
            has_summary=True,
            has_page_position=True,
            clarification_count=0
        )
        self.assertAlmostEqual(confidence, 0.6, places=2)
    
    def test_confidence_degrades_with_clarifications(self):
        confidence = self.tracker.calculate_confidence(
            has_content=False,
            has_summary=True,
            has_page_position=True,
            clarification_count=3
        )
        self.assertLess(confidence, 0.6)


if __name__ == '__main__':
    unittest.main()
