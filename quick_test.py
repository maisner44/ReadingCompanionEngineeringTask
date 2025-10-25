#!/usr/bin/env python3

import sys
import os

project_root = os.path.abspath(os.path.dirname(__file__))
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, src_path)
os.chdir(project_root)

print("="*70)
print("Quick Test - Reading Companion System")
print("="*70)
print()

try:
    print("1. Testing imports...")
    from src.domain.models.book import Book
    from src.domain.models.reader import ReaderProfile
    from src.domain.enums import RubricType
    print("   ✓ Domain models imported successfully")
    
    from src.services.adaptation.early_streak import EarlyStreakStrategy
    from src.services.adaptation.strategy import AdaptationEngine
    print("   ✓ Adaptation services imported successfully")
    
    from src.infrastructure.llm.client import LLMClient
    from src.infrastructure.database.repository import DatabaseRepository
    print("   ✓ Infrastructure components imported successfully")
    
    print()
    print("2. Testing domain models...")
    book = Book(
        title="Test Book",
        author="Test Author",
        reading_level=5.0
    )
    print(f"   ✓ Created book: {book.title}")
    
    profile = ReaderProfile(
        reader_id="test_001",
        name="Test Reader",
        age=8,
        grade_level=3,
        current_streak=2
    )
    print(f"   ✓ Created reader: {profile.name}, age {profile.age}")
    
    print()
    print("3. Testing adaptation strategies...")
    strategy = EarlyStreakStrategy()
    rubrics = strategy.select_rubrics(profile)
    difficulty = strategy.calculate_difficulty(profile)
    print(f"   ✓ Selected {len(rubrics)} rubrics")
    print(f"   ✓ Calculated difficulty: {difficulty:.2f}")
    
    print()
    print("4. Testing LLM client (with mock)...")
    llm = LLMClient()
    response = llm.generate("Test prompt about literal comprehension")
    print(f"   ✓ LLM response: {response[:50]}...")
    
    print()
    print("5. Testing database...")
    db = DatabaseRepository("test_db.db")
    saved = db.save_reader_profile(profile)
    print(f"   ✓ Saved reader profile: {saved}")
    
    loaded = db.get_reader_profile("test_001")
    print(f"   ✓ Loaded reader profile: {loaded.name if loaded else 'Not found'}")
    
    os.remove("test_db.db")
    print("   ✓ Cleaned up test database")
    
    print()
    print("="*70)
    print("✅ All quick tests passed!")
    print("="*70)
    print()
    print("Next steps:")
    print("  1. Run full test suite: python tests/run_tests.py")
    print("  2. Run main demo: python src/main.py")
    print("  3. See TESTING_GUIDE.md for detailed testing instructions")
    print()
    
except Exception as e:
    print()
    print("="*70)
    print("❌ Test failed!")
    print("="*70)
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
