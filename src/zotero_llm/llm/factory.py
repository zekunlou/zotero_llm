"""Factory for creating LLM provider instances."""

import shutil
from typing import Optional

from zotero_llm.config import Settings
from zotero_llm.llm.base import BaseLLMProvider
from zotero_llm.llm.claude_code import ClaudeCodeProvider
from zotero_llm.llm.gemini_api import GeminiAPIProvider
from zotero_llm.llm.gemini_cli import GeminiCLIProvider
from zotero_llm.utils.exceptions import ConfigurationError


class LLMFactory:
    """
    Factory for creating LLM provider instances.

    Supports multiple LLM providers including CLI-based and API-based options.
    Validates configuration and availability before creating providers.
    """

    SUPPORTED_PROVIDERS = {
        "claude-code": ClaudeCodeProvider,
        "gemini-cli": GeminiCLIProvider,
        "gemini-api": GeminiAPIProvider,
    }

    @staticmethod
    def _check_cli_available(cli_path: str) -> bool:
        """
        Check if a CLI tool is available in PATH.

        Args:
            cli_path: Path or name of the CLI executable

        Returns:
            True if the CLI is available, False otherwise
        """
        return shutil.which(cli_path) is not None

    @staticmethod
    def create(provider_name: str, settings: Settings) -> BaseLLMProvider:
        """
        Create an LLM provider instance.

        Args:
            provider_name: Name of the provider ("claude-code", "gemini-cli", "gemini-api")
            settings: Application settings containing API keys and CLI paths

        Returns:
            Configured LLM provider instance

        Raises:
            ConfigurationError: If the provider is invalid or not properly configured
        """
        provider_name = provider_name.lower()

        if provider_name not in LLMFactory.SUPPORTED_PROVIDERS:
            raise ConfigurationError(
                f"Unsupported LLM provider: {provider_name}. "
                f"Supported providers: {', '.join(LLMFactory.SUPPORTED_PROVIDERS.keys())}"
            )

        # Create provider based on type
        if provider_name == "claude-code":
            return LLMFactory._create_claude_code(settings)
        elif provider_name == "gemini-cli":
            return LLMFactory._create_gemini_cli(settings)
        elif provider_name == "gemini-api":
            return LLMFactory._create_gemini_api(settings)
        else:
            # Should never reach here due to validation above
            raise ConfigurationError(f"Unknown provider: {provider_name}")

    @staticmethod
    def _create_claude_code(settings: Settings) -> ClaudeCodeProvider:
        """
        Create a Claude Code CLI provider.

        Args:
            settings: Application settings

        Returns:
            Configured ClaudeCodeProvider instance

        Raises:
            ConfigurationError: If the Claude CLI is not available
        """
        cli_path = settings.claude_cli_path

        if not LLMFactory._check_cli_available(cli_path):
            raise ConfigurationError(
                f"Claude CLI not found at '{cli_path}'. "
                "Please install it or update the claude_cli_path setting."
            )

        return ClaudeCodeProvider(cli_path=cli_path)

    @staticmethod
    def _create_gemini_cli(settings: Settings) -> GeminiCLIProvider:
        """
        Create a Gemini CLI provider.

        Args:
            settings: Application settings

        Returns:
            Configured GeminiCLIProvider instance

        Raises:
            ConfigurationError: If the Gemini CLI is not available
        """
        cli_path = settings.gemini_cli_path

        if not LLMFactory._check_cli_available(cli_path):
            raise ConfigurationError(
                f"Gemini CLI not found at '{cli_path}'. "
                "Please install it or update the gemini_cli_path setting."
            )

        return GeminiCLIProvider(cli_path=cli_path)

    @staticmethod
    def _create_gemini_api(settings: Settings) -> GeminiAPIProvider:
        """
        Create a Gemini API provider.

        Args:
            settings: Application settings

        Returns:
            Configured GeminiAPIProvider instance

        Raises:
            ConfigurationError: If the Google API key is not configured
        """
        api_key = settings.google_api_key

        if not api_key:
            raise ConfigurationError(
                "Google API key is required for gemini-api provider. "
                "Please set the GOOGLE_API_KEY environment variable."
            )

        return GeminiAPIProvider(api_key=api_key, model_name=settings.gemini_api_model)

    @staticmethod
    def list_available_providers(settings: Settings) -> dict[str, bool]:
        """
        Check which providers are available based on current configuration.

        Args:
            settings: Application settings

        Returns:
            Dictionary mapping provider names to availability status
        """
        availability = {}

        # Check Claude Code CLI
        availability["claude-code"] = LLMFactory._check_cli_available(
            settings.claude_cli_path
        )

        # Check Gemini CLI
        availability["gemini-cli"] = LLMFactory._check_cli_available(
            settings.gemini_cli_path
        )

        # Check Gemini API
        availability["gemini-api"] = bool(settings.google_api_key)

        return availability
