"""Base classes and interfaces for LLM providers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class LLMResponse:
    """
    Response from an LLM provider.

    Attributes:
        content: The generated text content from the LLM
        model: The model identifier used for generation
        usage: Dictionary containing token usage statistics
        metadata: Optional additional metadata about the response
    """
    content: str
    model: str
    usage: Dict[str, int]
    metadata: Optional[Dict[str, any]] = field(default=None)


class BaseLLMProvider(ABC):
    """
    Abstract base class for all LLM providers.

    Defines the interface that all LLM providers must implement
    for analyzing text and images from academic papers.
    """

    @abstractmethod
    def analyze_text(self, text: str, prompt: str) -> LLMResponse:
        """
        Analyze text content using the LLM.

        Args:
            text: The text content to analyze (e.g., from a PDF)
            prompt: The analysis prompt/instruction for the LLM

        Returns:
            LLMResponse containing the analysis results

        Raises:
            LLMProviderError: If the analysis fails
        """
        pass

    @abstractmethod
    def analyze_images(self, images: List[bytes], prompt: str) -> LLMResponse:
        """
        Analyze image content using the LLM.

        Args:
            images: List of image data as bytes
            prompt: The analysis prompt/instruction for the LLM

        Returns:
            LLMResponse containing the analysis results

        Raises:
            LLMProviderError: If the analysis fails
        """
        pass

    @abstractmethod
    def analyze_multimodal(
        self,
        text: str,
        images: List[bytes],
        prompt: str
    ) -> LLMResponse:
        """
        Analyze both text and images together using the LLM.

        Args:
            text: The text content to analyze
            images: List of image data as bytes
            prompt: The analysis prompt/instruction for the LLM

        Returns:
            LLMResponse containing the analysis results

        Raises:
            LLMProviderError: If the analysis fails
        """
        pass
