# Quick Start Guide - Analysis Orchestration Module

## Basic Usage

### 1. Simple Analysis

```python
from zotero_llm.config import get_settings
from zotero_llm.zotero import ZoteroClient
from zotero_llm.llm import LLMFactory
from zotero_llm.analyzers import PaperAnalyzer

# Initialize
settings = get_settings()
client = ZoteroClient(settings)
factory = LLMFactory()

analyzer = PaperAnalyzer(
    settings=settings,
    zotero_client=client,
    llm_factory=factory
)

# Analyze a paper
result = analyzer.analyze_paper(
    paper_key="YOUR_PAPER_KEY",
    llm_provider="claude-code"  # or "gemini-api", "gemini-cli"
)

# Check result
print(result.analysis)
print(f"Tokens used: {result.token_usage}")
```

### 2. Save Results

```python
from pathlib import Path
from zotero_llm.analyzers import save_analysis_result

# Save to both Zotero and file
status = save_analysis_result(
    result=result,
    output_dir=Path("./analyses"),
    save_to_zotero=True,
    zotero_client=client
)

print(f"Saved to file: {status['file_path']}")
print(f"Saved to Zotero: {status['zotero_saved']}")
```

### 3. Different Analysis Types

```python
# Summary only
result = analyzer.analyze_paper(
    paper_key="ABC123",
    llm_provider="claude-code",
    analysis_type="summary"
)

# Methodology focus
result = analyzer.analyze_paper(
    paper_key="ABC123",
    llm_provider="gemini-api",
    analysis_type="methodology"
)

# Text only (no images)
result = analyzer.analyze_paper(
    paper_key="ABC123",
    llm_provider="claude-code",
    analysis_type="text-only"
)
```

### 4. Batch Analysis

```python
# Analyze multiple papers
results = analyzer.analyze_batch(
    paper_keys=["ABC123", "DEF456", "GHI789"],
    llm_provider="claude-code",
    analysis_type="summary",
    continue_on_error=True  # Don't stop on errors
)

# Process results
for result in results:
    if result.is_successful:
        print(f"✓ {result.title}")
    else:
        print(f"✗ {result.title}: {result.error}")
```

### 5. Custom Prompts

```python
custom_prompt = """
Please analyze this paper focusing on:
1. The main hypothesis
2. Experimental design
3. Statistical methods used
4. Key limitations
"""

result = analyzer.analyze_paper(
    paper_key="ABC123",
    llm_provider="claude-code",
    custom_prompt=custom_prompt
)
```

### 6. With OCR (for scanned PDFs)

```python
result = analyzer.analyze_paper(
    paper_key="ABC123",
    llm_provider="claude-code",
    use_ocr=True  # Enable OCR for scanned pages
)
```

## Analysis Types

| Type | Description |
|------|-------------|
| `comprehensive` | Full analysis with all available content (default) |
| `summary` | Concise summary of the paper |
| `methodology` | Focused analysis of methods |
| `concepts` | Key concepts and terminology |
| `text-only` | Analyze only text content (ignore images) |
| `images-only` | Analyze only images/figures |
| `multimodal` | Explicitly analyze both text and images |

## Output Formats

### Markdown Format

```python
# Get markdown (for files)
markdown = result.to_markdown()

# Save manually
Path("analysis.md").write_text(markdown)
```

### HTML Format

```python
# Get HTML (for Zotero notes)
html = result.to_html()

# Save manually
Path("analysis.html").write_text(html)
```

## Error Handling

```python
from zotero_llm.utils.exceptions import (
    ZoteroAPIError,
    LLMProviderError,
    PDFProcessingError
)

try:
    result = analyzer.analyze_paper(
        paper_key="ABC123",
        llm_provider="claude-code"
    )
except ZoteroAPIError as e:
    print(f"Zotero error: {e}")
except LLMProviderError as e:
    print(f"LLM error: {e}")
except PDFProcessingError as e:
    print(f"PDF error: {e}")
```

## Complete Example

```python
#!/usr/bin/env python3
"""Analyze papers from a Zotero collection."""

from pathlib import Path
from zotero_llm.config import get_settings
from zotero_llm.zotero import ZoteroClient
from zotero_llm.llm import LLMFactory
from zotero_llm.analyzers import PaperAnalyzer, save_analysis_result

def main():
    # Setup
    settings = get_settings()
    client = ZoteroClient(settings)
    factory = LLMFactory()

    # Create analyzer
    analyzer = PaperAnalyzer(
        settings=settings,
        zotero_client=client,
        llm_factory=factory
    )

    # Get papers from a collection
    papers = client.get_papers(collection="YOUR_COLLECTION_ID", limit=10)

    # Analyze each paper
    for paper in papers:
        print(f"\nAnalyzing: {paper.metadata.title}")

        try:
            # Analyze
            result = analyzer.analyze_paper(
                paper_key=paper.key,
                llm_provider="claude-code",
                analysis_type="summary"
            )

            # Save
            status = save_analysis_result(
                result=result,
                output_dir=Path("./analyses"),
                save_to_zotero=True,
                zotero_client=client
            )

            print(f"✓ Analysis completed")
            print(f"  Tokens: {result.token_usage}")
            print(f"  Saved: {status['file_path']}")

        except Exception as e:
            print(f"✗ Failed: {e}")
            continue

if __name__ == "__main__":
    main()
```

## Tips

1. **Start with summaries** - Use `analysis_type="summary"` for quick overviews
2. **Use batch processing** - More efficient for multiple papers
3. **Enable continue_on_error** - Don't let one failure stop everything
4. **Check token usage** - Monitor `result.token_usage` to track costs
5. **Save early, save often** - Use `save_analysis_result()` after each analysis
6. **Handle papers without PDFs** - Analyzer automatically falls back to metadata
7. **Use appropriate providers** - Different providers for different needs:
   - `claude-code`: Best for comprehensive analysis
   - `gemini-api`: Fast, good for batch processing
   - `gemini-cli`: Alternative to API

## Environment Setup

Required environment variables in `.env`:

```bash
# Zotero
ZOTERO_LIBRARY_ID=your_library_id
ZOTERO_LIBRARY_TYPE=user
ZOTERO_API_KEY=your_api_key

# LLM Providers (optional, depending on which you use)
GOOGLE_API_KEY=your_google_api_key

# Paths (optional)
CLAUDE_CLI_PATH=claude
GEMINI_CLI_PATH=gemini

# Output
OUTPUT_DIR=./output
LOG_LEVEL=INFO
```

## Next Steps

- Read the full documentation: [ANALYZERS_README.md](ANALYZERS_README.md)
- Review implementation details: [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
- Check available prompts: `zotero_llm/llm/prompts.py`
- Explore LLM providers: `zotero_llm/llm/`
