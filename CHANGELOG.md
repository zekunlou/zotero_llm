# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2025-12-30

### Added
- **Gemini API Migration**: Migrated from deprecated `google-generativeai` to `google.genai` SDK
- **New CLI Commands**:
  - `search` - Find papers by title or DOI with rich table output
  - `check-paper` - Inspect paper details without LLM analysis
- **WebDAV/Local Storage Support**: Added `ZOTERO_DATA_DIR` configuration for local Zotero storage
- **LLM Model Configuration**: Environment variables for selecting models (`GEMINI_API_MODEL`, `GEMINI_CLI_MODEL`, `CLAUDE_MODEL`)
- **Text Cleaning**: Automatic removal of null bytes and non-printable characters from PDF extraction

### Fixed
- **CLI Output Capture**: Fixed gemini-cli and claude-code to properly capture analysis output
- **JSON Parsing**: Updated claude-code to handle `result` field in JSON responses
- **Path Expansion**: Added `~` expansion for `ZOTERO_DATA_DIR` configuration
- **Null Byte Errors**: Added text cleaning to prevent subprocess errors with large PDFs

### Changed
- Updated all LLM providers to use latest models by default
- Improved error handling for WebDAV/local storage scenarios
- Enhanced CLI provider base class with plain text fallback

### Documentation
- Updated README with configuration examples
- Added comprehensive status tracking (STATUS.md)
- Created model selection implementation guide

## [0.1.0] - Initial Development

### Added
- Core PDF processing with PyMuPDF
- LLM provider architecture (Claude Code, Gemini CLI, Gemini API)
- Zotero API integration with pyzotero
- Analysis orchestration workflow
- CLI interface with 5 base commands
- Configuration management with Pydantic
- Rich terminal output support
