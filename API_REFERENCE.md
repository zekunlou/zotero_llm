# API Reference - Analysis Orchestration Module

## Module: zotero_llm.analyzers

### Exports

```python
from zotero_llm.analyzers import (
    PaperAnalyzer,
    AnalysisResult,
    save_to_zotero_note,
    save_to_file,
    save_analysis_result,
)
```

---

## Class: PaperAnalyzer

Main orchestrator for analyzing academic papers.

### Constructor

```python
PaperAnalyzer(
    settings: Settings,
    zotero_client: ZoteroClient,
    llm_factory: LLMFactory,
    output_dir: Optional[Path] = None
)
```

**Parameters:**
- `settings` (Settings): Application settings
- `zotero_client` (ZoteroClient): Initialized Zotero client
- `llm_factory` (LLMFactory): Factory for creating LLM providers
- `output_dir` (Optional[Path]): Directory for downloads (defaults to settings.output_dir)

### Methods

#### analyze_paper

```python
analyze_paper(
    paper_key: str,
    llm_provider: str,
    analysis_type: str = "comprehensive",
    use_ocr: bool = False,
    custom_prompt: Optional[str] = None
) -> AnalysisResult
```

Analyze a single paper from Zotero.

**Parameters:**
- `paper_key` (str): Zotero item key of the paper
- `llm_provider` (str): LLM provider name ("claude-code", "gemini-api", "gemini-cli")
- `analysis_type` (str): Type of analysis (default: "comprehensive")
  - Options: "comprehensive", "summary", "methodology", "concepts", "text-only", "images-only", "multimodal"
- `use_ocr` (bool): Enable OCR for scanned pages (default: False)
- `custom_prompt` (Optional[str]): Custom prompt to override defaults

**Returns:**
- `AnalysisResult`: Analysis result with metadata

**Raises:**
- `ZoteroAPIError`: If fetching the paper fails
- `LLMProviderError`: If the LLM analysis fails
- `ZoteroLLMError`: For other failures

**Example:**
```python
result = analyzer.analyze_paper(
    paper_key="ABC123XYZ",
    llm_provider="claude-code",
    analysis_type="comprehensive"
)
```

#### analyze_batch

```python
analyze_batch(
    paper_keys: List[str],
    llm_provider: str,
    analysis_type: str = "comprehensive",
    use_ocr: bool = False,
    custom_prompt: Optional[str] = None,
    continue_on_error: bool = True
) -> List[AnalysisResult]
```

Analyze multiple papers in batch.

**Parameters:**
- `paper_keys` (List[str]): List of Zotero item keys
- `llm_provider` (str): LLM provider name
- `analysis_type` (str): Type of analysis (default: "comprehensive")
- `use_ocr` (bool): Enable OCR (default: False)
- `custom_prompt` (Optional[str]): Custom prompt
- `continue_on_error` (bool): Continue if one paper fails (default: True)

**Returns:**
- `List[AnalysisResult]`: List of analysis results (may include errors)

**Example:**
```python
results = analyzer.analyze_batch(
    paper_keys=["ABC123", "DEF456", "GHI789"],
    llm_provider="gemini-api",
    continue_on_error=True
)
```

---

## Class: AnalysisResult

Data model for analysis results.

### Attributes

```python
@dataclass
class AnalysisResult:
    paper: Paper                      # The analyzed paper
    analysis: str                     # LLM-generated analysis
    analysis_type: str                # Type of analysis performed
    llm_provider: str                 # Provider used
    model: str                        # Model identifier
    timestamp: datetime = field(...)  # Analysis timestamp (auto)
    pdf_path: Optional[Path] = None   # Path to PDF (if available)
    has_images: bool = False          # Whether images were included
    has_text: bool = False            # Whether text was included
    token_usage: Dict[str, int] = field(...)  # Token usage stats
    metadata: Dict[str, any] = field(...)     # Additional metadata
    error: Optional[str] = None       # Error message if failed
```

### Properties

#### is_successful

```python
@property
def is_successful(self) -> bool
```

Returns True if analysis completed without errors.

#### title

```python
@property
def title(self) -> str
```

Returns the paper title.

#### authors

```python
@property
def authors(self) -> str
```

Returns formatted author names.

### Methods

#### to_markdown

```python
def to_markdown(self) -> str
```

Format the analysis result as a markdown document.

**Returns:**
- `str`: Markdown-formatted string

**Example:**
```python
markdown = result.to_markdown()
Path("analysis.md").write_text(markdown)
```

#### to_html

```python
def to_html(self) -> str
```

Format the analysis result as HTML for Zotero notes.

**Returns:**
- `str`: HTML-formatted string

**Example:**
```python
html = result.to_html()
client.add_note(paper_key, html)
```

---

## Function: save_to_zotero_note

Save analysis as a Zotero note.

```python
save_to_zotero_note(
    client: ZoteroClient,
    paper_key: str,
    analysis: str,
    format: str = "html"
) -> bool
```

**Parameters:**
- `client` (ZoteroClient): Initialized Zotero client
- `paper_key` (str): Zotero item key to attach note to
- `analysis` (str): Analysis content to save
- `format` (str): Format of analysis ("html" or "text")

**Returns:**
- `bool`: True if note was saved successfully

**Raises:**
- `StorageError`: If saving fails

**Example:**
```python
success = save_to_zotero_note(
    client=client,
    paper_key="ABC123",
    analysis=result.to_html(),
    format="html"
)
```

---

## Function: save_to_file

Save analysis to a file.

```python
save_to_file(
    output_dir: Path,
    paper_key: str,
    analysis: str,
    format: str = "md"
) -> Path
```

**Parameters:**
- `output_dir` (Path): Directory to save the file in
- `paper_key` (str): Paper key to use in filename
- `analysis` (str): Analysis content to save
- `format` (str): File format ("md", "txt", or "html")

**Returns:**
- `Path`: Path to the saved file

**Raises:**
- `StorageError`: If saving fails

**Example:**
```python
file_path = save_to_file(
    output_dir=Path("./analyses"),
    paper_key="ABC123",
    analysis=result.to_markdown(),
    format="md"
)
```

---

## Function: save_analysis_result

Save analysis to both Zotero and file system.

```python
save_analysis_result(
    result: AnalysisResult,
    output_dir: Path,
    save_to_zotero: bool = True,
    zotero_client: ZoteroClient = None
) -> Dict[str, Any]
```

**Parameters:**
- `result` (AnalysisResult): Analysis result to save
- `output_dir` (Path): Directory to save files in
- `save_to_zotero` (bool): Whether to save as Zotero note (default: True)
- `zotero_client` (ZoteroClient): Zotero client (required if save_to_zotero=True)

**Returns:**
- `Dict[str, Any]`: Status dictionary with keys:
  - `zotero_saved` (bool): Whether saved to Zotero
  - `file_saved` (bool): Whether saved to file
  - `file_path` (Optional[Path]): Path to saved file
  - `errors` (List[str]): List of errors (if any)

**Raises:**
- `StorageError`: If BOTH save methods fail
- `ValueError`: If save_to_zotero=True but zotero_client=None

**Example:**
```python
status = save_analysis_result(
    result=result,
    output_dir=Path("./output"),
    save_to_zotero=True,
    zotero_client=client
)

if status["zotero_saved"]:
    print("Saved to Zotero")
if status["file_saved"]:
    print(f"Saved to {status['file_path']}")
if status["errors"]:
    print(f"Errors: {status['errors']}")
```

---

## Type Definitions

### Analysis Types

```python
AnalysisType = Literal[
    "comprehensive",  # Full analysis with all content
    "summary",        # Concise summary
    "methodology",    # Focused on methods
    "concepts",       # Key concepts extraction
    "text-only",      # Text content only
    "images-only",    # Images/figures only
    "multimodal",     # Text and images together
]
```

### LLM Providers

```python
LLMProvider = Literal[
    "claude-code",   # Claude Code CLI
    "gemini-api",    # Google Gemini API
    "gemini-cli",    # Google Gemini CLI
]
```

### Storage Formats

```python
FileFormat = Literal["md", "txt", "html"]
NoteFormat = Literal["html", "text"]
```

---

## Exceptions

All exceptions are from `zotero_llm.utils.exceptions`:

- `ZoteroLLMError` - Base exception
  - `ConfigurationError` - Invalid configuration
  - `ZoteroAPIError` - Zotero API failures
  - `LLMProviderError` - LLM provider failures
    - `CLINotFoundError` - CLI tool not found
    - `CLITimeoutError` - CLI command timeout
  - `PDFProcessingError` - PDF processing failures
  - `StorageError` - Storage operation failures

---

## Dependencies

Required imports for using the analyzer:

```python
from pathlib import Path
from zotero_llm.config import Settings, get_settings
from zotero_llm.zotero import ZoteroClient
from zotero_llm.llm import LLMFactory
from zotero_llm.analyzers import (
    PaperAnalyzer,
    AnalysisResult,
    save_to_zotero_note,
    save_to_file,
    save_analysis_result,
)
```

---

## Workflow Diagram

```
PaperAnalyzer.analyze_paper()
    ↓
1. Fetch paper from Zotero (ZoteroClient)
    ↓
2. Download PDF attachment (ZoteroClient)
    ↓
3. Extract text & images (PDFProcessor)
    ↓
4. Clean text (clean_text utility)
    ↓
5. Generate prompt (prompts module)
    ↓
6. Create LLM provider (LLMFactory)
    ↓
7. Analyze content (BaseLLMProvider)
    ↓
8. Create AnalysisResult
    ↓
9. Save results (storage utilities)
```

---

## Version Information

- Module: `zotero_llm.analyzers`
- Location: `/Users/zekunlou/Projects/py_packages/zotero_llm/src/zotero_llm/analyzers/`
- Files:
  - `__init__.py` - Module exports
  - `models.py` - Data models
  - `paper_analyzer.py` - Main analyzer
  - `storage.py` - Storage utilities
