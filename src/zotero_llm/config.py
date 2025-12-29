"""Configuration management for zotero_llm using Pydantic."""

from pathlib import Path
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    All settings can be configured via:
    1. Environment variables
    2. .env file in the project root
    3. Default values (where applicable)
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Zotero Configuration (Required)
    zotero_library_id: str = Field(..., description="Zotero library ID")
    zotero_library_type: str = Field(
        default="user",
        description="Zotero library type: 'user' or 'group'"
    )
    zotero_api_key: str = Field(..., description="Zotero API key")

    # LLM API Keys (Optional - only needed for API providers)
    google_api_key: Optional[str] = Field(
        default=None,
        description="Google API key for Gemini API"
    )

    # CLI Tool Paths (Optional - defaults to PATH)
    claude_cli_path: str = Field(
        default="claude",
        description="Path to claude CLI executable"
    )
    gemini_cli_path: str = Field(
        default="gemini",
        description="Path to gemini CLI executable"
    )

    # Application Settings
    output_dir: Path = Field(
        default=Path("./output"),
        description="Directory for output files"
    )
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR)"
    )
    
    # Zotero Data Directory (Optional - for WebDAV/local file access)
    zotero_data_dir: Optional[Path] = Field(
        default=None,
        description="Path to Zotero data directory (e.g., ~/Zotero) for local file access"
    )
    
    # LLM Model Configuration (Optional)
    gemini_api_model: str = Field(
        default="gemini-3-flash-preview",
        description="Gemini API model name"
    )
    gemini_cli_model: str = Field(
        default="gemini-3-flash-preview",
        description="Gemini CLI model name"
    )
    claude_model: str = Field(
        default="claude-sonnet-4.5",
        description="Claude model name"
    )


    # Output Mode
    plain_output: bool = Field(
        default=False,
        alias="zotero_llm_plain",
        description="Use plain text output (no rich formatting)"
    )


# Singleton instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get application settings singleton."""
    global _settings
    if _settings is None:
        _settings = Settings()  # type: ignore
    return _settings


def reset_settings() -> None:
    """Reset settings singleton (useful for testing)."""
    global _settings
    _settings = None
