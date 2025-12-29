#!/usr/bin/env python3
"""Quick test script to verify analyzer module imports."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

try:
    print("Testing imports...")

    # Test basic imports
    from zotero_llm.analyzers import (
        PaperAnalyzer,
        AnalysisResult,
        save_to_zotero_note,
        save_to_file,
        save_analysis_result,
    )
    print("✓ All analyzer exports imported successfully")

    # Test individual modules
    from zotero_llm.analyzers.models import AnalysisResult as AnalysisResultDirect
    print("✓ Models module imported successfully")

    from zotero_llm.analyzers.storage import (
        save_to_zotero_note as save_note,
        save_to_file as save_file,
    )
    print("✓ Storage module imported successfully")

    from zotero_llm.analyzers.paper_analyzer import PaperAnalyzer as PaperAnalyzerDirect
    print("✓ PaperAnalyzer module imported successfully")

    # Test that classes can be instantiated (with dummy data)
    print("\nTesting class instantiation...")
    from zotero_llm.zotero.models import Paper, Metadata

    # Create a minimal paper for testing
    metadata = Metadata(title="Test Paper")
    paper = Paper(key="TEST123", metadata=metadata)

    # Create an analysis result
    result = AnalysisResult(
        paper=paper,
        analysis="Test analysis",
        analysis_type="comprehensive",
        llm_provider="test-provider",
        model="test-model"
    )
    print("✓ AnalysisResult instantiated successfully")

    # Test markdown generation
    markdown = result.to_markdown()
    assert "Test Paper" in markdown
    assert "Test analysis" in markdown
    print("✓ to_markdown() works")

    # Test HTML generation
    html = result.to_html()
    assert "Test Paper" in html
    assert "Test analysis" in html
    print("✓ to_html() works")

    print("\n✅ All tests passed!")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
