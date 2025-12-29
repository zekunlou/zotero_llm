"""Custom exceptions for zotero_llm."""


class ZoteroLLMError(Exception):
    """Base exception for all zotero_llm errors."""
    pass


class ConfigurationError(ZoteroLLMError):
    """Raised when configuration is invalid or missing."""
    pass


class ZoteroAPIError(ZoteroLLMError):
    """Raised when Zotero API calls fail."""
    pass


class LLMProviderError(ZoteroLLMError):
    """Raised when LLM provider operations fail."""
    pass


class CLINotFoundError(LLMProviderError):
    """Raised when a CLI tool is not found in PATH."""
    pass


class CLITimeoutError(LLMProviderError):
    """Raised when a CLI command times out."""
    pass


class PDFProcessingError(ZoteroLLMError):
    """Raised when PDF processing fails."""
    pass


class StorageError(ZoteroLLMError):
    """Raised when storing results fails."""
    pass
