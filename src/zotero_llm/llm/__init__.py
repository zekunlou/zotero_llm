"""LLM provider module for zotero_llm."""

from zotero_llm.llm.base import BaseLLMProvider, LLMResponse
from zotero_llm.llm.claude_code import ClaudeCodeProvider
from zotero_llm.llm.cli_provider import CLIProvider
from zotero_llm.llm.factory import LLMFactory
from zotero_llm.llm.gemini_api import GeminiAPIProvider
from zotero_llm.llm.gemini_cli import GeminiCLIProvider
from zotero_llm.llm.prompts import (
    PROMPTS,
    PromptTemplate,
    create_custom_prompt,
    get_analysis_prompt,
    get_multimodal_prompt,
    get_prompt,
)

__all__ = [
    # Base classes
    "BaseLLMProvider",
    "LLMResponse",
    "CLIProvider",
    # Provider implementations
    "ClaudeCodeProvider",
    "GeminiCLIProvider",
    "GeminiAPIProvider",
    # Factory
    "LLMFactory",
    # Prompts
    "PROMPTS",
    "PromptTemplate",
    "get_prompt",
    "get_analysis_prompt",
    "get_multimodal_prompt",
    "create_custom_prompt",
]
