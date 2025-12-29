# CLI Implementation Documentation

## Overview

The `zotero_llm` CLI is a comprehensive command-line interface built using Click and Rich that provides an intuitive way to interact with Zotero libraries and analyze papers using LLMs.

## Architecture

### Core Components

1. **Click Framework**: Provides the command structure, argument parsing, and help system
2. **Rich Library**: Handles beautiful terminal output with tables, panels, and progress indicators
3. **CLIContext**: Custom context object that passes settings and console state between commands

### File Location

- **Main CLI**: `/Users/zekunlou/Projects/py_packages/zotero_llm/src/zotero_llm/cli.py`
- **Entry Point**: Configured in `pyproject.toml` as `zotero-llm = zotero_llm.cli:main`

## Commands

### 1. `setup` - Interactive Configuration Wizard

**Purpose**: Guide users through initial configuration

**Features**:
- Prompts for Zotero credentials (library ID, library type, API key)
- Optional Google API key configuration
- Creates `.env` file with proper structure
- Validates configuration after creation
- Checks available LLM providers

**Usage**:
```bash
zotero-llm setup
```

**Implementation Details**:
- Uses `rich.prompt.Prompt` for interactive input
- Uses `rich.prompt.Confirm` for yes/no questions
- Masks sensitive inputs (API keys) using `password=True`
- Creates `.env` file in current working directory
- Tests configuration by attempting to load settings

### 2. `check-llm` - Verify LLM Tools Availability

**Purpose**: Show which LLM providers are available

**Features**:
- Checks if Claude CLI is available in PATH
- Checks if Gemini CLI is available in PATH
- Checks if Google API key is configured
- Displays results in a formatted table (Rich mode) or plain text
- Returns exit code 0 if at least one provider is available, 1 otherwise

**Usage**:
```bash
zotero-llm check-llm
zotero-llm check-llm --plain
```

**Output Example** (Rich mode):
```
┏━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┓
┃ Provider    ┃ Status        ┃ Notes              ┃
┡━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━┩
│ claude-code │ Available     │ CLI-based provider │
│ gemini-cli  │ Not Available │ Install Gemini CLI │
│ gemini-api  │ Available     │ API-based provider │
└─────────────┴───────────────┴────────────────────┘
```

**Implementation Details**:
- Uses `LLMFactory.list_available_providers()` to check availability
- Handles missing configuration gracefully
- Suggests setup command if configuration is missing

### 3. `list-papers` - List Papers from Zotero

**Purpose**: Display papers from Zotero library

**Options**:
- `--collection TEXT`: Filter by collection key
- `--limit INTEGER`: Maximum papers to display (default: 10)

**Features**:
- Shows progress spinner while fetching papers
- Displays papers in a formatted table with:
  - Key (Zotero item key)
  - Title
  - Authors (up to 2, plus "et al.")
  - Year
  - PDF availability indicator
- Handles empty library gracefully
- Plain mode: Simple text output, one paper per line

**Usage**:
```bash
zotero-llm list-papers --limit 20
zotero-llm list-papers --collection ABC123 --limit 10
zotero-llm list-papers --plain
```

**Implementation Details**:
- Uses `ZoteroClient.get_papers()` to fetch papers
- Shows progress indicators with Rich Progress
- Truncates long titles and author lists for table display
- Color-codes PDF availability (green=yes, red=no)

### 4. `analyze` - Analyze a Paper

**Purpose**: Analyze a paper using an LLM provider

**Arguments**:
- `PAPER_KEY`: Zotero item key (required)

**Options**:
- `--llm TEXT`: LLM provider (required, choices: claude-code, gemini-cli, gemini-api)
- `--task TEXT`: Analysis task type (default: comprehensive)
- `--use-ocr`: Enable OCR for scanned PDFs
- `--save-file`: Save analysis to a file
- `--no-note`: Don't save to Zotero note

**Analysis Tasks**:
- `comprehensive`: Full analysis (default)
- `summary`: Concise summary
- `concepts`: Key concepts and terms
- `methodology`: Detailed methodology
- `figures`: Visual content analysis

**Features**:
- Fetches paper metadata from Zotero
- Downloads PDF attachment
- Extracts text (with optional OCR)
- Analyzes using selected LLM provider
- Displays analysis in a formatted panel
- Saves to file if requested
- Saves as Zotero note by default

**Usage**:
```bash
# Basic analysis
zotero-llm analyze ABC123 --llm claude-code

# Summary with file saving
zotero-llm analyze XYZ789 --llm gemini-api --task summary --save-file

# OCR-enabled analysis
zotero-llm analyze DEF456 --llm gemini-cli --use-ocr
```

**Implementation Details**:
- Uses `ZoteroClient` for paper fetching and note creation
- Uses `PDFProcessor` for text extraction
- Uses `LLMFactory` to create provider instances
- Uses `get_analysis_prompt()` to generate prompts
- Shows progress at each step with Rich Progress
- Handles errors gracefully with helpful messages

**Error Handling**:
- ConfigurationError → Suggests running setup
- ZoteroAPIError → Suggests checking credentials
- PDFProcessingError → Suggests using --use-ocr
- LLMProviderError → Suggests checking LLM installation

### 5. `interactive` - Interactive Menu Mode

**Purpose**: Provide a menu-driven interface for common operations

**Features**:
- Menu options:
  1. List papers
  2. Analyze paper
  3. Check LLM tools
  4. Exit
- Prompts for parameters interactively
- Loops until user chooses Exit
- Uses Rich prompts for better UX

**Usage**:
```bash
zotero-llm interactive
```

**Implementation Details**:
- Uses `rich.prompt.Prompt` for menu selection
- Uses `rich.prompt.Confirm` for yes/no questions
- Invokes other CLI commands programmatically using Click context
- Validates LLM provider availability before offering choices

## Global Options

### `--plain` Flag

Available on all commands. Forces plain text output without colors or special formatting.

**Use Cases**:
- Scripts and automation
- Pipes and redirects
- Non-TTY environments
- Minimal terminals

**Environment Variable**:
Can also be set via `ZOTERO_LLM_PLAIN=1`

## Output Modes

### Rich Mode (Default)

When output is to a TTY and `--plain` is not set:
- Colorful tables with borders
- Progress spinners and bars
- Formatted panels for results
- Emoji and special characters
- Syntax highlighting

### Plain Mode

When `--plain` is set or output is not a TTY:
- Simple text output
- No ANSI codes
- No special characters
- Suitable for parsing

## Error Handling

The CLI provides comprehensive error handling:

### Configuration Errors
```
Error: Configuration not found or invalid.
Please run 'zotero-llm setup' first.
```

### Zotero API Errors
```
Zotero API Error: [error message]
Please check your credentials and network connection.
```

### LLM Provider Errors
```
LLM Configuration Error: [error message]
Run 'zotero-llm check-llm' to see available providers.
```

### PDF Processing Errors
```
PDF Processing Error: [error message]
Tip: Try using --use-ocr for scanned PDFs
```

## Integration with Existing Modules

### Configuration (`zotero_llm.config`)
- Uses `get_settings()` to load configuration
- Uses `reset_settings()` in setup command
- Validates settings using Pydantic

### Console (`zotero_llm.utils.console`)
- Uses `get_console()` for Rich console instances
- Uses `reset_console()` when switching modes
- Automatically handles TTY detection

### Zotero Client (`zotero_llm.zotero.client`)
- `get_papers()` for listing papers
- `get_paper_by_id()` for fetching specific papers
- `get_attachment()` for downloading PDFs
- `add_note()` for saving analysis results

### LLM Factory (`zotero_llm.llm.factory`)
- `create()` for creating provider instances
- `list_available_providers()` for checking availability

### PDF Processor (`zotero_llm.processors.pdf`)
- `extract_text()` for text extraction
- OCR support via `use_ocr` parameter

### Prompts (`zotero_llm.llm.prompts`)
- `get_analysis_prompt()` for generating task-specific prompts

## Testing

### Unit Tests

Located in `/Users/zekunlou/Projects/py_packages/zotero_llm/tests/test_cli.py`

**Test Coverage**:
- Help message display for all commands
- Argument and option validation
- Plain flag functionality
- Command structure and requirements

**Running Tests**:
```bash
pytest tests/test_cli.py
```

### Integration Tests

Marked with `@pytest.mark.integration`:
- Require valid configuration
- Test actual API calls
- Run with: `pytest -m integration`

## Usage Examples

See `/Users/zekunlou/Projects/py_packages/zotero_llm/examples/cli_usage.py` for comprehensive examples.

## Design Decisions

### Click vs Other CLI Frameworks
- **Choice**: Click
- **Reason**: Industry standard, excellent documentation, decorator-based API

### Rich for Output
- **Choice**: Rich library
- **Reason**: Beautiful output, automatic TTY detection, progress indicators

### Context Object Pattern
- **Choice**: Custom CLIContext class
- **Reason**: Share state between commands, avoid global variables

### Error Handling Strategy
- **Choice**: Specific exception types with helpful messages
- **Reason**: Guide users to solutions, improve UX

### Plain Mode Support
- **Choice**: Dual output modes (Rich/Plain)
- **Reason**: Support both interactive use and automation

## Future Enhancements

Potential improvements:

1. **Batch Analysis**: Analyze multiple papers at once
2. **Search Command**: Search papers by query
3. **Export Command**: Export analysis results in various formats
4. **Configuration Management**: Commands to view/update configuration
5. **History**: Track analysis history
6. **Templates**: Custom analysis templates
7. **Plugins**: Extensible architecture for custom analyzers

## Troubleshooting

### Command Not Found

If `zotero-llm` command is not found:

```bash
# Ensure package is installed
pip install -e .

# Check if it's in PATH
which zotero-llm

# Run directly with Python
python -m zotero_llm.cli
```

### Import Errors

If imports fail:

```bash
# Verify package structure
ls src/zotero_llm/

# Check if package is importable
python -c "import zotero_llm; print('OK')"
```

### Rich Output Not Working

If Rich formatting doesn't work:

```bash
# Check if terminal supports colors
echo $TERM

# Force plain mode
zotero-llm --plain list-papers

# Or set environment variable
export ZOTERO_LLM_PLAIN=1
```

## Conclusion

The CLI implementation provides a production-ready, user-friendly interface to the zotero_llm functionality. It follows best practices for CLI design, provides comprehensive error handling, and supports both interactive and automated use cases.
