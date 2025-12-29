# CLAUDE Instructions

## Description

This is a Python project for analyzing academic papers using LLMs with Zotero integration.

## Dependencies

- [`pyzotero`](https://github.com/urschrei/pyzotero) - For interacting with Zotero libraries
- [`pymupdf`](https://pymupdf.readthedocs.io/) - For PDF text/image extraction
- LLMs: local CLI clients or APIs
    - **Claude Code** - Local CLI (`claude` command)
    - **Gemini CLI** - Local CLI (`gemini` command)
    - **Gemini API** - Direct Google API calls
    - Future: Claude API, others to be added

## Workflow

1. **Fetch papers** from Zotero using `pyzotero`
2. **Extract content** from PDFs (text + images) using PyMuPDF
3. **Analyze** with LLM (local CLI or API)
4. **Store results** in Zotero notes or files

## Running Code

**IMPORTANT**: Always use conda env `dev_zotero_llm` for all development work.

```bash
# Run Python scripts
zsh -c "source ~/.zshrc; conda run -n dev_zotero_llm python your_script.py"

# Install packages
zsh -c "source ~/.zshrc; conda run -n dev_zotero_llm pip install -e '.[dev]'"
```

## Current Progress

### ✅ Phase 1: Basic Structure (COMPLETED)

**Directory Structure:**
```
zotero_llm/
├── src/zotero_llm/
│   ├── config.py              # Pydantic Settings configuration
│   ├── utils/
│   │   ├── exceptions.py       # Custom exceptions
│   │   └── console.py          # Rich/plain output handling
│   ├── zotero/                 # Zotero integration (TODO)
│   ├── processors/             # PDF processing (TODO)
│   ├── llm/                    # LLM providers (TODO)
│   └── analyzers/              # Analysis orchestration (TODO)
├── tests/                      # Test suite
├── examples/                   # Example scripts
├── pyproject.toml              # Package config with all dependencies
├── .env.example                # Environment template
├── .gitignore                  # Git ignore
└── README.md                   # Full documentation
```

**Installed Dependencies:**
- ✅ pyzotero, pymupdf, pillow
- ✅ google-generativeai (for Gemini API)
- ✅ click, rich, pydantic, python-dotenv
- ✅ Dev tools: pytest, black, ruff, mypy

**Package Installation:**
- ✅ Installed in conda env `dev_zotero_llm` in editable mode

### ✅ Phase 2: Core Modules (COMPLETED)

**1. LLM Providers** (`src/zotero_llm/llm/`) - 7 files:
   - ✅ `base.py` - Abstract base classes (BaseLLMProvider, LLMResponse)
   - ✅ `cli_provider.py` - Base for subprocess CLI providers
   - ✅ `api_provider.py` - Base for API providers
   - ✅ `claude_code.py` - Claude Code CLI integration
   - ✅ `gemini_cli.py` - Gemini CLI integration
   - ✅ `gemini_api.py` - Gemini API integration
   - ✅ `factory.py` - LLMFactory for provider selection

**2. PDF Processing** (`src/zotero_llm/processors/`) - 3 files:
   - ✅ `pdf.py` - PyMuPDF wrapper for text/image extraction
   - ✅ `text_extractor.py` - Text cleaning utilities
   - ✅ `image_extractor.py` - Image processing utilities

**3. Zotero Integration** (`src/zotero_llm/zotero/`) - 2 files:
   - ✅ `client.py` - Zotero API wrapper
   - ✅ `models.py` - Pydantic models for Paper, Author, Metadata

**4. Analysis Orchestration** (`src/zotero_llm/analyzers/`) - 4 files:
   - ✅ `models.py` - AnalysisResult dataclass with export methods
   - ✅ `storage.py` - Save results to Zotero notes or files
   - ✅ `paper_analyzer.py` - PaperAnalyzer orchestrating full workflow
   - ✅ `__init__.py` - Module exports

**5. CLI Interface** (`src/zotero_llm/cli.py`) - 750+ lines:
   - ✅ `setup` - Interactive configuration wizard
   - ✅ `check-llm` - Verify LLM tools availability
   - ✅ `list-papers` - List papers from Zotero
   - ✅ `analyze` - Analyze paper with LLM
   - ✅ `interactive` - Menu-driven interface
   - ✅ Rich/plain output modes with `--plain` flag

### 🔄 Phase 3: Testing & Documentation (IN PROGRESS)

**Current Status:**
- 📝 Documentation created: API reference, implementation summaries, quick start guides
- 📝 Example scripts created: CLI usage examples
- 📝 Unit test templates created: CLI tests
- ✅ **Module imports verified:** Package successfully imports
- ✅ **PDF processing tested:** Successfully extracts text, images, and metadata from test_example.pdf
  - Extracted 13,773 characters of text
  - Found and extracted 1 embedded image (26,869 bytes)
  - Rendered page as PNG image (439,959 bytes at 150 DPI)
- ⏳ **IN PROGRESS:** Fixing pyzotero error class imports (need to update exception names)
- ⏳ **NEXT:** Complete CLI testing with plain output mode

**Remaining Work:**
1. ✅ **FIXED:** Updated all pyzotero exception imports in `zotero/client.py`
   - Fixed: `InvalidItemFields` → `InvalidItemFieldsError`
   - Fixed: `ParamNotPassed` → `ParamNotPassedError`
   - Fixed: `ResourceNotFound` → `ResourceNotFoundError`
   - Fixed: `UserNotAuthorised` → `UserNotAuthorisedError`
2. ⏳ **TODO:** Complete CLI command testing (started, need to finish)
3. ⏳ **TODO:** Consider updating to `google.genai` package (current `google.generativeai` is deprecated)

**CLI Status:**
- ✅ `zotero-llm --help` works correctly, shows all 5 commands
- ⏳ Need to test: `check-llm`, `setup`, `list-papers`, `analyze` commands

## Implementation Notes

### LLM Provider Architecture

**Three provider types:**
1. **claude-code** (CLI) - Uses `claude -p "prompt" --output-format json`
2. **gemini-cli** (CLI) - Uses `gemini -p "prompt" --output-format json`
3. **gemini-api** (API) - Direct Google Generative AI SDK calls

**CLI Provider Pattern:**
- Use `subprocess.run()` for CLI execution
- Pass text via stdin or arguments
- Pass images via file paths (Claude) or `@image_path` syntax (Gemini)
- Parse JSON output into standard `LLMResponse` format
- Handle errors: CLI not found, timeout, JSON parse errors

### PDF Processing

**Using PyMuPDF (fitz):**
- Text extraction: `page.get_text()` with OCR fallback
- Image extraction: `doc.extract_image(xref)` for embedded images
- Page rendering: `page.get_pixmap(matrix=matrix)` for full-page images
- DPI: 72 for preview, 150-300 for quality

### Configuration

**Environment Variables (.env):**
```bash
# Required
ZOTERO_LIBRARY_ID=your_library_id
ZOTERO_API_KEY=your_api_key

# Optional
GOOGLE_API_KEY=your_google_api_key
CLAUDE_CLI_PATH=claude
GEMINI_CLI_PATH=gemini
OUTPUT_DIR=./output
ZOTERO_LLM_PLAIN=0  # Set to 1 for plain text output
```
