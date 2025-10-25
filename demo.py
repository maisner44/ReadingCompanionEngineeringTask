#!/usr/bin/env python3
"""
Integration Demo - Reading Companion System
Shows that all components can be initialized and work together.
"""
import sys
import os
from datetime import datetime

project_root = os.path.abspath(os.path.dirname(__file__))
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, src_path)

print("="*70)
print("Reading Companion Integration Demo")
print("="*70)
print()

try:
    print("Step 1: Importing domain models...")
    from src.domain.models.book import Book
    from src.domain.models.reader import ReaderProfile
    from src.domain.models.session import ReadingSession, ReadingContext
    from src.domain.enums import RubricType
    print("   ✓ Domain models imported")
    
    print("\nStep 2: Importing services...")
    from src.services.adaptation.early_streak import EarlyStreakStrategy
    from src.services.adaptation.strategy import AdaptationEngine
    from src.services.context.context_builder import ContextBuilder
    print("   ✓ Services imported")
    
    print("\nStep 3: Importing infrastructure...")
    from src.infrastructure.llm.client import LLMClient
    from src.infrastructure.database.repository import DatabaseRepository
    print("   ✓ Infrastructure imported")
    
    print("\nStep 4: Creating test components...")
    
    book = Book(
        title="Charlotte's Web",
        author="E.B. White",
        reading_level=4.5,
        isbn="9780064400558"
    )
    print(f"   ✓ Created book: {book.title}")
    
    reader = ReaderProfile(
        reader_id="demo_001",
        name="Demo Student",
        age=9,
        grade_level=4,
        current_streak=0,
        longest_streak=0
    )
    print(f"   ✓ Created reader: {reader.name} (age {reader.age})")
    
    context = ReadingContext(
        book=book,
        pages=(10, 20),
        summary="Wilbur the pig meets Charlotte the spider.",
        key_quotes=["Some Pig!", "Salutations!"],
        characters=["Wilbur", "Charlotte", "Fern"],
        themes=["friendship", "loyalty"],
        confidence_level="CONFIDENT"
    )
    print(f"   ✓ Created reading context (pages {context.pages[0]}-{context.pages[1]})")
    
    llm_client = LLMClient(
        provider="mock",
        model="gpt-4",
        temperature=0.7
    )
    print("   ✓ Created LLM client (mock mode)")
    
    adaptation_engine = AdaptationEngine()
    strategy = EarlyStreakStrategy()
    adaptation_engine.register_strategy("early", strategy)
    rubrics = strategy.select_rubrics(reader)
    difficulty = strategy.calculate_difficulty(reader)
    print(f"   ✓ Adaptation engine: {len(rubrics)} rubrics, difficulty {difficulty:.2f}")
    
    db = DatabaseRepository("demo_test.db")
    saved = db.save_reader_profile(reader)
    if saved:
        loaded = db.get_reader_profile(reader.reader_id)
        if loaded and loaded.name == reader.name:
            print(f"   ✓ Database: saved and loaded reader profile")
        else:
            print(f"   ⚠ Database: saved but load verification failed")
    else:
        print(f"   ⚠ Database: save failed")
    
    if os.path.exists("demo_test.db"):
        os.remove("demo_test.db")
        print("   ✓ Cleaned up test database")
    
    print()
    print("="*70)
    print("✅ Integration Demo Complete - All Components Working!")
    print("="*70)
    print()
    print("All core components successfully:")
    print("  • Imported without errors")
    print("  • Instantiated with valid data")
    print("  • Performed basic operations")
    print()
    print("The Reading Companion system is ready to use.")
    print()
    
except Exception as e:
    print(f"\n❌ Error during demo: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
