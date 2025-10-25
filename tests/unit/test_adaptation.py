import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

import unittest
from src.domain.models.reader import ReaderProfile
from src.domain.enums import RubricType
from src.services.adaptation.early_streak import EarlyStreakStrategy
from src.services.adaptation.mid_streak import MidStreakStrategy
from src.services.adaptation.long_streak import LongStreakStrategy
from src.services.adaptation.strategy import AdaptationEngine


class TestAdaptationStrategies(unittest.TestCase):
    def setUp(self):
        self.young_profile = ReaderProfile(
            reader_id="test_young",
            name="Young Reader",
            age=7,
            grade_level=2,
            current_streak=1
        )
        
        self.mid_profile = ReaderProfile(
            reader_id="test_mid",
            name="Mid Reader",
            age=10,
            grade_level=5,
            current_streak=4
        )
        
        self.advanced_profile = ReaderProfile(
            reader_id="test_advanced",
            name="Advanced Reader",
            age=12,
            grade_level=7,
            current_streak=10,
            strengths={"literal_comprehension": 0.9}
        )
    
    def test_early_streak_strategy(self):
        strategy = EarlyStreakStrategy()
        
        rubrics = strategy.select_rubrics(self.young_profile)
        self.assertIsInstance(rubrics, list)
        self.assertTrue(len(rubrics) > 0)
        
        difficulty = strategy.calculate_difficulty(self.young_profile)
        self.assertGreaterEqual(difficulty, 0.2)
        self.assertLessEqual(difficulty, 0.5)
        
        tone = strategy.get_tone(self.young_profile)
        self.assertEqual(tone.encouragement_level, 0.9)
        self.assertEqual(tone.challenge_level, 0.3)
    
    def test_mid_streak_strategy(self):
        strategy = MidStreakStrategy()
        
        rubrics = strategy.select_rubrics(self.mid_profile)
        self.assertIsInstance(rubrics, list)
        
        total_weight = sum(weight for _, weight in rubrics)
        self.assertAlmostEqual(total_weight, 1.0, places=2)
        
        difficulty = strategy.calculate_difficulty(self.mid_profile)
        self.assertGreaterEqual(difficulty, 0.3)
        self.assertLessEqual(difficulty, 0.7)
    
    def test_long_streak_strategy(self):
        strategy = LongStreakStrategy()
        
        rubrics = strategy.select_rubrics(self.advanced_profile)
        self.assertIsInstance(rubrics, list)
        
        difficulty = strategy.calculate_difficulty(self.advanced_profile)
        self.assertGreaterEqual(difficulty, 0.5)
        self.assertLessEqual(difficulty, 0.9)
        
        tone = strategy.get_tone(self.advanced_profile)
        self.assertEqual(tone.challenge_level, 0.8)
    
    def test_adaptation_engine(self):
        engine = AdaptationEngine()
        engine.register_strategy("early", EarlyStreakStrategy())
        engine.register_strategy("mid", MidStreakStrategy())
        engine.register_strategy("long", LongStreakStrategy())
        
        early_strategy = engine.get_strategy_for_profile(self.young_profile)
        self.assertIsInstance(early_strategy, EarlyStreakStrategy)
        
        mid_strategy = engine.get_strategy_for_profile(self.mid_profile)
        self.assertIsInstance(mid_strategy, MidStreakStrategy)
        
        long_strategy = engine.get_strategy_for_profile(self.advanced_profile)
        self.assertIsInstance(long_strategy, LongStreakStrategy)


if __name__ == '__main__':
    unittest.main()
