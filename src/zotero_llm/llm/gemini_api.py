"""Gemini API provider implementation."""

from typing import List, Optional

try:
    import google.generativeai as genai
    from google.generativeai.types import GenerateContentResponse
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

from zotero_llm.llm.base import BaseLLMProvider, LLMResponse
from zotero_llm.utils.exceptions import ConfigurationError, LLMProviderError


class GeminiAPIProvider(BaseLLMProvider):
    """
    LLM provider using the Google Gemini API.

    Uses the google.generativeai SDK to interact with Gemini models
    for text and multimodal analysis.
    """

    def __init__(
        self,
        api_key: str,
        model_name: str = "gemini-1.5-pro",
        **kwargs
    ):
        """
        Initialize the Gemini API provider.

        Args:
            api_key: Google API key for Gemini
            model_name: Name of the Gemini model to use (default: "gemini-1.5-pro")
            **kwargs: Additional configuration options

        Raises:
            ConfigurationError: If the Gemini SDK is not installed
        """
        if not GEMINI_AVAILABLE:
            raise ConfigurationError(
                "google-generativeai package is not installed. "
                "Install it with: pip install google-generativeai"
            )

        if not api_key:
            raise ConfigurationError(
                "Google API key is required for Gemini API provider"
            )

        genai.configure(api_key=api_key)
        self.model_name = model_name
        self.model = genai.GenerativeModel(model_name)
        self.generation_config = kwargs.get("generation_config", None)
        self.safety_settings = kwargs.get("safety_settings", None)

    def _create_response(
        self,
        gemini_response: 'GenerateContentResponse'
    ) -> LLMResponse:
        """
        Convert Gemini API response to LLMResponse.

        Args:
            gemini_response: Response from the Gemini API

        Returns:
            LLMResponse object

        Raises:
            LLMProviderError: If the response format is invalid
        """
        try:
            content = gemini_response.text

            # Extract usage metadata
            usage = {}
            if hasattr(gemini_response, 'usage_metadata'):
                usage_metadata = gemini_response.usage_metadata
                usage = {
                    "input_tokens": getattr(usage_metadata, 'prompt_token_count', 0),
                    "output_tokens": getattr(usage_metadata, 'candidates_token_count', 0),
                    "total_tokens": getattr(usage_metadata, 'total_token_count', 0),
                }

            # Extract additional metadata
            metadata = {}
            if hasattr(gemini_response, 'prompt_feedback'):
                metadata['prompt_feedback'] = str(gemini_response.prompt_feedback)

            return LLMResponse(
                content=content,
                model=self.model_name,
                usage=usage,
                metadata=metadata if metadata else None
            )

        except Exception as e:
            raise LLMProviderError(
                f"Failed to parse Gemini API response: {e}"
            ) from e

    def analyze_text(self, text: str, prompt: str) -> LLMResponse:
        """
        Analyze text content using Gemini API.

        Args:
            text: The text content to analyze
            prompt: The analysis prompt

        Returns:
            LLMResponse containing the analysis results

        Raises:
            LLMProviderError: If the analysis fails
        """
        try:
            full_prompt = f"{prompt}\n\nText to analyze:\n{text}"

            response = self.model.generate_content(
                full_prompt,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )

            return self._create_response(response)

        except Exception as e:
            raise LLMProviderError(
                f"Gemini API text analysis failed: {e}"
            ) from e

    def analyze_images(self, images: List[bytes], prompt: str) -> LLMResponse:
        """
        Analyze image content using Gemini API.

        Args:
            images: List of image data as bytes
            prompt: The analysis prompt

        Returns:
            LLMResponse containing the analysis results

        Raises:
            LLMProviderError: If the analysis fails
        """
        try:
            # Gemini API accepts images as PIL Image objects or as bytes
            from PIL import Image
            import io

            pil_images = []
            for img_data in images:
                pil_images.append(Image.open(io.BytesIO(img_data)))

            # Create content list with prompt and images
            content = [prompt]
            content.extend(pil_images)

            response = self.model.generate_content(
                content,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )

            return self._create_response(response)

        except Exception as e:
            raise LLMProviderError(
                f"Gemini API image analysis failed: {e}"
            ) from e

    def analyze_multimodal(
        self,
        text: str,
        images: List[bytes],
        prompt: str
    ) -> LLMResponse:
        """
        Analyze both text and images using Gemini API.

        Args:
            text: The text content to analyze
            images: List of image data as bytes
            prompt: The analysis prompt

        Returns:
            LLMResponse containing the analysis results

        Raises:
            LLMProviderError: If the analysis fails
        """
        try:
            from PIL import Image
            import io

            # Convert bytes to PIL Images
            pil_images = []
            for img_data in images:
                pil_images.append(Image.open(io.BytesIO(img_data)))

            # Create multimodal content
            full_prompt = f"{prompt}\n\nText content:\n{text}\n\nPlease analyze the text along with the provided images."

            content = [full_prompt]
            content.extend(pil_images)

            response = self.model.generate_content(
                content,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )

            return self._create_response(response)

        except Exception as e:
            raise LLMProviderError(
                f"Gemini API multimodal analysis failed: {e}"
            ) from e
