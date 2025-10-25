#!/bin/bash

echo "========================================================================"
echo "Reading Companion - Complete Test Suite"
echo "========================================================================"
echo ""

FAILED=0

echo "Step 1: Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python not found. Please install Python 3.11+"
    exit 1
fi
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $PYTHON_VERSION"
echo ""

echo "Step 2: Installing dependencies..."
pip install -q -r requirements.txt
if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi
echo ""

echo "Step 3: Running quick test..."
python3 quick_test.py
if [ $? -eq 0 ]; then
    echo "✓ Quick test passed"
else
    echo "❌ Quick test failed"
    FAILED=1
fi
echo ""

echo "Step 4: Running unit tests..."
python3 tests/run_tests.py
if [ $? -eq 0 ]; then
    echo "✓ Unit tests passed"
else
    echo "❌ Unit tests failed"
    FAILED=1
fi
echo ""

echo "Step 5: Running integration demo..."
python3 demo.py
if [ $? -eq 0 ]; then
    echo "✓ Integration demo passed"
else
    echo "❌ Integration demo failed"
    FAILED=1
fi
echo ""

echo "========================================================================"
if [ $FAILED -eq 0 ]; then
    echo "✅ ALL TESTS PASSED"
    echo "========================================================================"
    echo ""
    echo "Your Reading Companion implementation is working correctly!"
    echo ""
    echo "Next steps:"
    echo "  - Review TESTING_GUIDE.md for advanced testing"
    echo "  - Check TEST_README.md for component-level tests"
    echo "  - Explore src/main.py to see integration examples"
    echo ""
else
    echo "❌ SOME TESTS FAILED"
    echo "========================================================================"
    echo ""
    echo "Please review the errors above and:"
    echo "  - Check PYTHONPATH is set correctly"
    echo "  - Verify all dependencies are installed"
    echo "  - See TESTING_GUIDE.md for troubleshooting"
    echo ""
    exit 1
fi
