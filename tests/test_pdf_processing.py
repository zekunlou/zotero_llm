#!/usr/bin/env python
"""Test PDF processing with sample PDF file."""

from pathlib import Path
from zotero_llm.processors.pdf import PDFProcessor
from zotero_llm.processors.text_extractor import clean_text


def test_pdf_extraction():
    """Test PDF text and image extraction with test_example.pdf."""
    # Get test PDF path
    test_pdf = Path(__file__).parent / "test_example.pdf"

    if not test_pdf.exists():
        print(f"ERROR: Test PDF not found at {test_pdf}")
        return False

    print(f"Testing PDF processing with: {test_pdf.name}")
    print(f"File size: {test_pdf.stat().st_size:,} bytes")
    print("-" * 60)

    # Test PDF processing
    try:
        with PDFProcessor(test_pdf) as processor:
            # Extract metadata
            metadata = processor.get_metadata()
            print(f"\nMetadata:")
            print(f"  Title: {metadata.get('title', 'N/A')}")
            print(f"  Author: {metadata.get('author', 'N/A')}")
            print(f"  Subject: {metadata.get('subject', 'N/A')}")
            print(f"  Pages: {metadata.get('pages', 'N/A')}")

            # Extract text
            print(f"\nExtracting text...")
            raw_text = processor.extract_text(use_ocr=False)
            print(f"  Raw text length: {len(raw_text):,} characters")

            # Clean text
            cleaned = clean_text(raw_text)
            print(f"  Cleaned text length: {len(cleaned):,} characters")

            # Show first 500 characters
            print(f"\nFirst 500 characters of cleaned text:")
            print("-" * 60)
            print(cleaned[:500])
            print("-" * 60)

            # Extract images
            print(f"\nExtracting images...")
            images = processor.extract_images()
            print(f"  Found {len(images)} embedded images")

            for i, img_data in enumerate(images[:3], 1):  # Show first 3
                print(f"  Image {i}: {len(img_data):,} bytes")

            if len(images) > 3:
                print(f"  ... and {len(images) - 3} more images")

            # Test page rendering
            print(f"\nRendering first page as image...")
            page_img_data = processor.extract_page_as_image(page_num=0, dpi=150)
            print(f"  Page image: {len(page_img_data):,} bytes (PNG format)")

        print("\n" + "=" * 60)
        print("✓ PDF processing test PASSED")
        print("=" * 60)
        return True

    except Exception as e:
        print(f"\n✗ PDF processing test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_pdf_extraction()
    exit(0 if success else 1)
