# CLI Quick Reference Guide

## Installation

```bash
# Install package
pip install -e .

# Verify installation
zotero-llm --help
```

## Initial Setup

```bash
# Interactive configuration wizard
zotero-llm setup
```

This creates a `.env` file with your credentials.

## Command Summary

| Command | Description |
|---------|-------------|
| `setup` | Configure Zotero credentials and API keys |
| `check-llm` | Check available LLM providers |
| `list-papers` | List papers from Zotero library |
| `analyze` | Analyze a paper using an LLM |
| `interactive` | Interactive menu-driven mode |

## Common Commands

### Check LLM Tools

```bash
# Check which LLM providers are available
zotero-llm check-llm
```

### List Papers

```bash
# List 10 most recent papers (default)
zotero-llm list-papers

# List 20 papers
zotero-llm list-papers --limit 20

# List papers from specific collection
zotero-llm list-papers --collection ABC123

# Plain text output (for scripts)
zotero-llm list-papers --plain
```

### Analyze Papers

```bash
# Basic analysis using Claude Code
zotero-llm analyze PAPER_KEY --llm claude-code

# Summary using Gemini API
zotero-llm analyze PAPER_KEY --llm gemini-api --task summary

# Analysis with all options
zotero-llm analyze PAPER_KEY \
  --llm claude-code \
  --task comprehensive \
  --use-ocr \
  --save-file \
  --no-note
```

## Analysis Tasks

| Task | Description |
|------|-------------|
| `comprehensive` | Full analysis (default) |
| `summary` | Concise summary |
| `concepts` | Key concepts and terms |
| `methodology` | Detailed methodology |
| `figures` | Visual content analysis |

## LLM Providers

| Provider | Type | Requirements |
|----------|------|--------------|
| `claude-code` | CLI | Claude CLI installed |
| `gemini-cli` | CLI | Gemini CLI installed |
| `gemini-api` | API | GOOGLE_API_KEY set |

## Options Reference

### Global Options

```bash
--plain              # Plain text output (no colors/formatting)
--help               # Show help message
```

### list-papers Options

```bash
--collection TEXT    # Filter by collection key
--limit INTEGER      # Max papers to list (default: 10)
```

### analyze Options

```bash
--llm TEXT          # LLM provider (required)
                    # Choices: claude-code, gemini-cli, gemini-api

--task TEXT         # Analysis task (default: comprehensive)
                    # Choices: comprehensive, summary, concepts,
                    #          methodology, figures

--use-ocr           # Enable OCR for scanned PDFs

--save-file         # Save analysis to file

--no-note           # Don't save to Zotero note
```

## Environment Variables

```bash
# Configuration (set in .env file)
ZOTERO_LIBRARY_ID=your_library_id
ZOTERO_LIBRARY_TYPE=user
ZOTERO_API_KEY=your_api_key
GOOGLE_API_KEY=your_google_key

# Output mode
ZOTERO_LLM_PLAIN=1  # Force plain text output

# Application settings
OUTPUT_DIR=./output
LOG_LEVEL=INFO
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | General error |
| 130 | Cancelled by user (Ctrl+C) |

## Examples

### Complete Workflow

```bash
# 1. Setup
zotero-llm setup

# 2. Check LLM tools
zotero-llm check-llm

# 3. List papers
zotero-llm list-papers --limit 10

# 4. Analyze a paper (replace ABC123 with actual key)
zotero-llm analyze ABC123 --llm claude-code --save-file
```

### Scripting Example

```bash
#!/bin/bash
# Analyze all recent papers

# Use plain mode for scripting
export ZOTERO_LLM_PLAIN=1

# Get paper keys (simple parsing)
zotero-llm list-papers --limit 5 --plain | \
  grep "^Key:" | \
  cut -d' ' -f2 | \
  while read key; do
    echo "Analyzing $key..."
    zotero-llm analyze "$key" \
      --llm gemini-api \
      --task summary \
      --save-file
  done
```

### Python Usage

```python
from click.testing import CliRunner
from zotero_llm.cli import cli

runner = CliRunner()

# List papers
result = runner.invoke(cli, ['list-papers', '--limit', '10'])
print(result.output)

# Analyze a paper
result = runner.invoke(cli, [
    'analyze',
    'ABC123',
    '--llm', 'claude-code',
    '--task', 'summary'
])
print(result.output)
```

## Troubleshooting

### Configuration Error

```
Error: Configuration not found or invalid.
→ Solution: Run 'zotero-llm setup'
```

### LLM Not Available

```
Error: Claude CLI not found
→ Solution: Install with 'npm install -g @anthropic-ai/claude-code'
```

### No PDF Attachment

```
Error: This paper does not have a PDF attachment.
→ Solution: Add PDF to paper in Zotero first
```

### Empty PDF Text

```
Warning: No text extracted from PDF.
→ Solution: Use '--use-ocr' flag for scanned PDFs
```

### Zotero API Error

```
Error: Failed to fetch papers
→ Solutions:
  - Check internet connection
  - Verify API key in .env
  - Check library ID is correct
```

## Tips

1. **Use Interactive Mode** for exploration:
   ```bash
   zotero-llm interactive
   ```

2. **Save Analyses** for future reference:
   ```bash
   zotero-llm analyze KEY --llm claude-code --save-file
   ```

3. **Plain Mode for Automation**:
   ```bash
   zotero-llm list-papers --plain | grep "some-term"
   ```

4. **Check Help** for any command:
   ```bash
   zotero-llm COMMAND --help
   ```

5. **Test Configuration** after setup:
   ```bash
   zotero-llm check-llm
   zotero-llm list-papers --limit 1
   ```

## Getting Help

```bash
# General help
zotero-llm --help

# Command-specific help
zotero-llm setup --help
zotero-llm check-llm --help
zotero-llm list-papers --help
zotero-llm analyze --help
zotero-llm interactive --help
```

## File Locations

```
./output/               # Analysis output files
./output/pdfs/          # Downloaded PDFs
.env                    # Configuration file
.env.example            # Example configuration
```

## Links

- **Zotero API Keys**: https://www.zotero.org/settings/keys
- **Google API Key**: https://makersuite.google.com/app/apikey
- **Claude CLI**: https://www.npmjs.com/package/@anthropic-ai/claude-code
- **Gemini CLI**: https://www.npmjs.com/package/gemini-cli
