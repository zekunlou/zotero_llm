"""Text extraction and processing utilities for PDF documents."""

import re
from typing import Dict, Optional


def clean_text(text: str) -> str:
    """Clean and normalize extracted text from PDF.

    This function performs various cleaning operations on raw PDF text:
    - Removes excessive whitespace
    - Normalizes line breaks
    - Removes common PDF artifacts (ligatures, special characters)
    - Fixes hyphenated words at line breaks
    - Normalizes Unicode characters

    Args:
        text: Raw text extracted from PDF.

    Returns:
        Cleaned and normalized text.
    """
    if not text:
        return ""

    # Normalize Unicode
    text = text.replace('\u00a0', ' ')  # Non-breaking space
    text = text.replace('\u2019', "'")  # Right single quotation mark
    text = text.replace('\u2018', "'")  # Left single quotation mark
    text = text.replace('\u201c', '"')  # Left double quotation mark
    text = text.replace('\u201d', '"')  # Right double quotation mark
    text = text.replace('\u2013', '-')  # En dash
    text = text.replace('\u2014', '--')  # Em dash

    # Handle common ligatures
    text = text.replace('\ufb00', 'ff')
    text = text.replace('\ufb01', 'fi')
    text = text.replace('\ufb02', 'fl')
    text = text.replace('\ufb03', 'ffi')
    text = text.replace('\ufb04', 'ffl')

    # Fix hyphenated words at line breaks
    # Match word-\n followed by word continuation
    text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)

    # Normalize multiple spaces to single space
    text = re.sub(r' {2,}', ' ', text)

    # Normalize multiple line breaks to maximum of 2
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Remove spaces at start/end of lines
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)

    # Remove leading/trailing whitespace from entire text
    text = text.strip()

    return text


def extract_sections(text: str) -> Dict[str, str]:
    """Attempt to identify and extract common academic paper sections.

    This function tries to identify standard sections in academic papers
    such as Abstract, Introduction, Methods, Results, Discussion, Conclusion,
    and References. The extraction is heuristic-based and may not work for
    all paper formats.

    Args:
        text: Full text of the document.

    Returns:
        Dictionary mapping section names to their content. Sections that
        cannot be identified will not be included in the dictionary.
        Common keys include: 'abstract', 'introduction', 'methods',
        'results', 'discussion', 'conclusion', 'references'.

    Note:
        This is a best-effort extraction. Papers with non-standard formatting
        or section names may not be correctly parsed.
    """
    sections = {}

    if not text:
        return sections

    # Common section headers (case-insensitive patterns)
    section_patterns = {
        'abstract': r'\n\s*abstract\s*\n',
        'introduction': r'\n\s*(?:1\.?\s*)?introduction\s*\n',
        'methods': r'\n\s*(?:\d+\.?\s*)?(?:methods?|materials?\s+and\s+methods?|methodology)\s*\n',
        'results': r'\n\s*(?:\d+\.?\s*)?results?\s*\n',
        'discussion': r'\n\s*(?:\d+\.?\s*)?discussion\s*\n',
        'conclusion': r'\n\s*(?:\d+\.?\s*)?conclusions?\s*\n',
        'references': r'\n\s*(?:references?|bibliography|works?\s+cited)\s*\n',
    }

    # Find all section positions
    section_positions = {}
    for section_name, pattern in section_patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            section_positions[section_name] = match.end()

    # If no sections found, return empty dict
    if not section_positions:
        return sections

    # Sort sections by position
    sorted_sections = sorted(section_positions.items(), key=lambda x: x[1])

    # Extract content between section markers
    for i, (section_name, start_pos) in enumerate(sorted_sections):
        # Determine end position (start of next section or end of text)
        if i < len(sorted_sections) - 1:
            end_pos = sorted_sections[i + 1][1]
        else:
            end_pos = len(text)

        # Extract and clean section content
        section_content = text[start_pos:end_pos].strip()

        # Remove section header if it's still at the start
        section_content = re.sub(
            r'^\s*(?:\d+\.?\s*)?' + section_name + r'\s*\n',
            '',
            section_content,
            flags=re.IGNORECASE
        ).strip()

        sections[section_name] = section_content

    return sections
