# Analysis Orchestration Module

The `zotero_llm.analyzers` module provides the main orchestration logic for analyzing academic papers using LLMs. It coordinates the workflow between Zotero, PDF processing, and LLM providers.

## Overview

The analyzer module consists of three main components:

1. **PaperAnalyzer** - Main orchestrator that coordinates the entire analysis workflow
2. **AnalysisResult** - Data model for storing and formatting analysis results
3. **Storage utilities** - Functions for saving results to Zotero notes and files

## Components

### PaperAnalyzer

The `PaperAnalyzer` class is the main orchestrator that ties together all the components of the zotero_llm package:

```python
from zotero_llm.config import get_settings
from zotero_llm.zotero import ZoteroClient
from zotero_llm.llm import LLMFactory
from zotero_llm.analyzers import PaperAnalyzer

settings = get_settings()
client = ZoteroClient(settings)
factory = LLMFactory()

analyzer = PaperAnalyzer(
    settings=settings,
    zotero_client=client,
    llm_factory=factory,
    output_dir=settings.output_dir  # Optional
)
```

#### Analysis Workflow

The `analyze_paper()` method orchestrates the following workflow:

1. **Fetch paper from Zotero** - Retrieves paper metadata and attachment info
2. **Download PDF** - Downloads the PDF attachment if available
3. **Extract content** - Extracts text and images from the PDF using PDFProcessor
4. **Clean text** - Cleans and normalizes extracted text
5. **Generate prompt** - Creates appropriate prompt based on analysis type
6. **LLM analysis** - Sends content to LLM provider for analysis
7. **Create result** - Packages everything into an AnalysisResult object

#### Analysis Types

The analyzer supports multiple analysis types:

- **comprehensive** - Full analysis with all available content (default)
- **summary** - Concise summary of the paper
- **methodology** - Focused analysis of methods
- **concepts** - Key concepts and terminology
- **text-only** - Analyze only text content (ignore images)
- **images-only** - Analyze only images/figures
- **multimodal** - Explicitly analyze both text and images together

Example:

```python
result = analyzer.analyze_paper(
    paper_key="ABC123XYZ",
    llm_provider="claude-code",
    analysis_type="comprehensive",
    use_ocr=False,
    custom_prompt=None  # Optional custom prompt
)
```

#### Batch Analysis

Analyze multiple papers at once:

```python
results = analyzer.analyze_batch(
    paper_keys=["ABC123", "DEF456", "GHI789"],
    llm_provider="gemini-api",
    analysis_type="summary",
    use_ocr=False,
    continue_on_error=True  # Continue if one paper fails
)
```

#### Graceful Fallback

The analyzer handles edge cases gracefully:

- **No PDF attachment** - Falls back to analyzing abstract and metadata only
- **PDF extraction fails** - Uses metadata-only analysis
- **Empty PDF** - Uses metadata-only analysis
- **Encrypted PDF** - Logs error and uses metadata-only analysis

### AnalysisResult

The `AnalysisResult` dataclass stores all information about an analysis:

```python
@dataclass
class AnalysisResult:
    paper: Paper                    # The analyzed paper
    analysis: str                   # LLM-generated analysis
    analysis_type: str             # Type of analysis performed
    llm_provider: str              # Provider used (e.g., "claude-code")
    model: str                     # Model identifier
    timestamp: datetime            # When analysis was performed
    pdf_path: Optional[Path]       # Path to PDF (if available)
    has_images: bool               # Whether images were included
    has_text: bool                 # Whether text was included
    token_usage: Dict[str, int]    # Token usage statistics
    metadata: Dict[str, any]       # Additional metadata
    error: Optional[str]           # Error message if analysis failed
```

#### Properties

- `is_successful` - Returns True if analysis completed without errors
- `title` - Convenience property for paper title
- `authors` - Formatted author names

#### Formatting

The result can be formatted in multiple ways:

```python
# Markdown format (for files)
markdown = result.to_markdown()

# HTML format (for Zotero notes)
html = result.to_html()
```

Both formats include:
- Paper metadata (title, authors, year, journal, DOI, etc.)
- Abstract (if available)
- Analysis metadata (type, provider, model, timestamp, token usage)
- The analysis itself
- Generation timestamp footer

### Storage Utilities

Three functions for saving analysis results:

#### save_to_zotero_note

Save analysis as a Zotero note attached to the paper:

```python
from zotero_llm.analyzers import save_to_zotero_note

success = save_to_zotero_note(
    client=zotero_client,
    paper_key="ABC123",
    analysis=result.to_html(),
    format="html"  # or "text"
)
```

#### save_to_file

Save analysis to a file:

```python
from zotero_llm.analyzers import save_to_file

file_path = save_to_file(
    output_dir=Path("./output"),
    paper_key="ABC123",
    analysis=result.to_markdown(),
    format="md"  # or "txt", "html"
)
```

#### save_analysis_result

Combined save function that saves to both Zotero and file:

```python
from zotero_llm.analyzers import save_analysis_result

status = save_analysis_result(
    result=result,
    output_dir=Path("./output"),
    save_to_zotero=True,
    zotero_client=client
)

# Returns status dict:
# {
#     "zotero_saved": bool,
#     "file_saved": bool,
#     "file_path": Optional[Path],
#     "errors": List[str]
# }
```

The function will:
- Save to Zotero as HTML note (if requested and client provided)
- Save to file system as Markdown
- Return status information
- Continue even if one method fails
- Raise error only if BOTH methods fail

## Complete Example

Here's a complete example showing the full workflow:

```python
from pathlib import Path
from zotero_llm.config import get_settings
from zotero_llm.zotero import ZoteroClient
from zotero_llm.llm import LLMFactory
from zotero_llm.analyzers import (
    PaperAnalyzer,
    save_analysis_result
)

# Initialize components
settings = get_settings()
client = ZoteroClient(settings)
factory = LLMFactory()

# Create analyzer
analyzer = PaperAnalyzer(
    settings=settings,
    zotero_client=client,
    llm_factory=factory
)

# Analyze a paper
result = analyzer.analyze_paper(
    paper_key="ABC123XYZ",
    llm_provider="claude-code",
    analysis_type="comprehensive",
    use_ocr=False
)

# Check if successful
if result.is_successful:
    print(f"Analysis completed successfully!")
    print(f"Model: {result.model}")
    print(f"Tokens used: {result.token_usage}")
else:
    print(f"Analysis failed: {result.error}")

# Save results
save_status = save_analysis_result(
    result=result,
    output_dir=Path("./analyses"),
    save_to_zotero=True,
    zotero_client=client
)

if save_status["zotero_saved"]:
    print("✓ Saved to Zotero")

if save_status["file_saved"]:
    print(f"✓ Saved to {save_status['file_path']}")

if save_status["errors"]:
    print(f"⚠ Errors: {save_status['errors']}")
```

## Error Handling

The module uses custom exceptions from `zotero_llm.utils.exceptions`:

- **ZoteroAPIError** - Raised when Zotero API calls fail
- **LLMProviderError** - Raised when LLM operations fail
- **PDFProcessingError** - Raised when PDF processing fails
- **StorageError** - Raised when saving results fails
- **ZoteroLLMError** - Base exception for other errors

All errors are properly logged using Python's logging module.

## Logging

The module uses structured logging throughout. Enable debug logging to see detailed workflow information:

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

Key log messages include:
- Paper fetch operations
- PDF download and processing
- Text and image extraction
- LLM provider interactions
- Save operations
- Error details and stack traces

## Architecture

The `PaperAnalyzer` integrates with:

- **ZoteroClient** (`zotero_llm.zotero`) - Fetch papers and add notes
- **PDFProcessor** (`zotero_llm.processors`) - Extract text and images
- **LLMFactory** (`zotero_llm.llm`) - Create LLM provider instances
- **BaseLLMProvider** (`zotero_llm.llm.base`) - Analyze content
- **Prompts** (`zotero_llm.llm.prompts`) - Generate analysis prompts
- **Settings** (`zotero_llm.config`) - Configuration management

This design provides:
- **Separation of concerns** - Each module has a single responsibility
- **Dependency injection** - Components are passed in, not created internally
- **Testability** - Easy to mock dependencies for testing
- **Flexibility** - Easy to swap implementations
- **Robustness** - Comprehensive error handling

## File Structure

```
src/zotero_llm/analyzers/
├── __init__.py          # Module exports
├── models.py            # AnalysisResult dataclass
├── paper_analyzer.py    # Main PaperAnalyzer class
└── storage.py           # Storage utilities
```

## Future Enhancements

Potential future improvements:

1. **Caching** - Cache extracted PDF content to avoid re-processing
2. **Parallel batch processing** - Process multiple papers concurrently
3. **Progress callbacks** - Allow monitoring batch analysis progress
4. **Custom extractors** - Plugin system for custom content extraction
5. **Analysis comparison** - Compare analyses from different providers
6. **Incremental analysis** - Update existing analyses with new content
7. **Export formats** - Additional export formats (JSON, LaTeX, etc.)

## Dependencies

The module requires:

- `pyzotero` - Zotero API client
- `pymupdf` (fitz) - PDF processing
- `pydantic` - Data validation
- Python 3.8+

All dependencies are specified in the project's `pyproject.toml` or `requirements.txt`.
