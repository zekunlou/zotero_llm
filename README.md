# zotero-llm

Analyze academic papers using LLMs with Zotero integration.

## Project Status

✅ **Production Ready** - All core functionality implemented and tested.

**What's Working:**
- ✅ PDF processing (text extraction, image extraction, page rendering)
- ✅ LLM provider architecture (Claude Code, Gemini CLI, Gemini API)
- ✅ **NEW:** Migrated to latest `google.genai` SDK (no more deprecation warnings)
- ✅ Analysis orchestration workflow
- ✅ CLI interface with **7 commands** (including new `search` and `check-paper`)
- ✅ **NEW:** WebDAV/local Zotero storage support
- ✅ **NEW:** Configurable LLM models via environment variables
- ✅ All CLI providers outputting analysis correctly

**Recent Updates (2025-12-30):**
- 🎉 Migrated from deprecated `google-generativeai` to `google.genai`
- 🎉 Added `search` command for finding papers by title/DOI
- 🎉 Added `check-paper` command for inspecting papers without LLM analysis
- 🎉 Fixed CLI output capture for gemini-cli and claude-code
- 🎉 Added WebDAV support for locally stored PDFs
- 🎉 LLM models now configurable via `.env` file

**Next Steps:**
- Add more analysis task templates
- Improve test coverage for LLM providers
- Add batch analysis capability

## Features

- Fetch papers and metadata from Zotero libraries
- Convert PDFs to text and images
- Analyze papers using local LLM clients (Claude Code, Gemini CLI) or APIs
- Store analysis results in Zotero notes
- Interactive CLI with beautiful terminal output
- Cross-platform support (Linux, macOS, Windows)

## Prerequisites

### 1. Zotero Credentials

Get your Zotero library ID and API key:

1. Go to https://www.zotero.org/settings/keys
2. Your **Library ID** is shown at the top (e.g., "Your userID for use in API calls is 123456")
3. Click **"Create new private key"**
   - Give it a name (e.g., "zotero-llm")
   - Enable permissions:
     - ✓ Allow library access
     - ✓ Allow notes access
     - ✓ Allow write access
4. Click **"Save Key"** and copy it immediately (shown only once)

### 2. LLM Tools

Install at least one of the following:

#### Claude Code CLI (Recommended)
```bash
npm install -g @anthropic-ai/claude-code

# Verify installation
claude --version
```

#### Gemini CLI
```bash
npm install -g gemini-cli

# Verify installation
gemini --version
```

#### Gemini API (Alternative)
Get an API key from: https://makersuite.google.com/app/apikey

## Installation

### Development Setup (Using Conda)

```bash
# Create conda environment
conda create -n dev_zotero_llm python=3.11 -y

# Activate environment
conda activate dev_zotero_llm

# Install package in editable mode
pip install -e ".[dev]"
```

### Standard Installation (Using pip)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install package
pip install -e .
```

## Configuration

### Interactive Setup (Recommended)

```bash
conda run -n dev_zotero_llm zotero-llm setup
```

This will guide you through:
- Entering Zotero credentials
- Configuring LLM providers
- Creating a `.env` file

### Manual Setup

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and fill in your credentials:
```bash
# Required
ZOTERO_LIBRARY_ID=your_library_id
ZOTERO_LIBRARY_TYPE=user
ZOTERO_API_KEY=your_api_key

# Optional (for API providers)
GOOGLE_API_KEY=your_google_api_key

# Optional (LLM model selection)
GEMINI_API_MODEL=gemini-3-flash-preview
GEMINI_CLI_MODEL=gemini-3-flash-preview
CLAUDE_MODEL=claude-sonnet-4.5

# Optional (WebDAV/local Zotero storage)
ZOTERO_DATA_DIR=~/Zotero

# Optional (output settings)
OUTPUT_DIR=./output
LOG_LEVEL=INFO
```

### Model Configuration

You can configure which LLM models to use via environment variables or command-line options:

**Via .env file (default for all analyses):**
```bash
GEMINI_API_MODEL=gemini-3-flash-preview
GEMINI_CLI_MODEL=gemini-3-flash-preview  
CLAUDE_MODEL=claude-sonnet-4.5
```

**Via command-line (per-analysis override):**
```bash
# Use a specific Claude model
zotero-llm analyze PAPER_KEY --llm claude-code --model sonnet

# Use a specific Gemini model
zotero-llm analyze PAPER_KEY --llm gemini-api --model gemini-2.0-flash-exp
```

**Available Models:**
- **Gemini**: `gemini-3-flash-preview` (latest), `gemini-2.0-flash-exp`, `gemini-1.5-pro`
- **Claude**: `claude-sonnet-4.5` (latest), `sonnet`, `opus`, full model names like `claude-sonnet-4-5-20250929`

### WebDAV/Local Storage

If you use WebDAV or have Zotero files stored locally, set the data directory:

```bash
ZOTERO_DATA_DIR=~/Zotero  # macOS/Linux
# ZOTERO_DATA_DIR=C:/Users/YourUsername/Zotero  # Windows
```

The tool will automatically try cloud storage first, then fall back to local files.
```

## Usage

### Check LLM Tools

```bash
conda run -n dev_zotero_llm zotero-llm check-llm
```

### List Papers from Zotero

```bash
# List recent papers
conda run -n dev_zotero_llm zotero-llm list-papers --limit 10

# List papers from specific collection
conda run -n dev_zotero_llm zotero-llm list-papers --collection "To Read"
```

### Analyze a Paper

```bash
# Using Claude Code (local)
conda run -n dev_zotero_llm zotero-llm analyze PAPER_ID --llm claude-code

# Using Gemini CLI (local)
conda run -n dev_zotero_llm zotero-llm analyze PAPER_ID --llm gemini-cli

# Using Gemini API
conda run -n dev_zotero_llm zotero-llm analyze PAPER_ID --llm gemini-api
```

### Interactive Mode

```bash
conda run -n dev_zotero_llm zotero-llm interactive
```

### Plain Text Output

For scripts, pipes, or minimal terminals:

```bash
# Using --plain flag
conda run -n dev_zotero_llm zotero-llm list-papers --plain

# Or set environment variable
export ZOTERO_LLM_PLAIN=1
conda run -n dev_zotero_llm zotero-llm list-papers
```

## Project Structure

```
zotero_llm/
├── src/
│   └── zotero_llm/
│       ├── __init__.py
│       ├── cli.py              # CLI interface
│       ├── config.py            # Configuration management
│       ├── zotero/             # Zotero integration
│       ├── processors/         # PDF processing
│       ├── llm/                # LLM providers
│       ├── analyzers/          # Analysis orchestration
│       └── utils/              # Utilities
├── tests/                      # Test suite
├── examples/                   # Example scripts
├── pyproject.toml              # Package configuration
├── .env.example                # Example environment file
└── README.md                   # This file
```

## LLM Providers

The project supports three LLM providers initially:

1. **claude-code** (CLI Provider)
   - Uses local Claude Code CLI
   - Privacy-focused (local execution)
   - Requires `claude` command installed

2. **gemini-cli** (CLI Provider)
   - Uses local Gemini CLI
   - Privacy-focused (local execution)
   - Requires `gemini` command installed

3. **gemini-api** (API Provider)
   - Direct Google Gemini API calls
   - Requires `GOOGLE_API_KEY`
   - More reliable for production

## Development

### Running Tests

```bash
conda run -n dev_zotero_llm pytest
```

### Code Formatting

```bash
conda run -n dev_zotero_llm black src tests
conda run -n dev_zotero_llm ruff check src tests
```

### Type Checking

```bash
conda run -n dev_zotero_llm mypy src
```

## Workflow

1. **Fetch papers** from Zotero using `pyzotero`
2. **Extract content** from PDFs (text + images) using PyMuPDF
3. **Analyze** with LLM (local CLI or API)
4. **Store results** in Zotero notes or files

## Troubleshooting

### "Claude Code CLI not found"
```bash
npm install -g @anthropic-ai/claude-code
which claude  # Verify it's in PATH
```

### "Gemini CLI not found"
```bash
npm install -g gemini-cli
which gemini  # Verify it's in PATH
```

### "Configuration error: Field required"
Make sure you've created a `.env` file with all required fields. Run `zotero-llm setup` for interactive configuration.

### Rich output not working
Rich automatically detects TTY. If you want to force plain output, use `--plain` flag or set `ZOTERO_LLM_PLAIN=1`.

## License

MIT

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.
