"""Gemini API provider implementation using google.genai SDK."""

from typing import List, Optional, Dict, Any

try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

from zotero_llm.llm.base import BaseLLMProvider, LLMResponse
from zotero_llm.utils.exceptions import ConfigurationError, LLMProviderError


class GeminiAPIProvider(BaseLLMProvider):
    """
    LLM provider using the Google Gemini API.

    Uses the google.genai SDK to interact with Gemini models
    for text and multimodal analysis.
    """

    def __init__(
        self,
        api_key: str,
        model_name: str = "gemini-3-flash-preview",
        **kwargs
    ):
        """
        Initialize the Gemini API provider.

        Args:
            api_key: Google API key for Gemini
            model_name: Name of the Gemini model to use (default: "gemini-3-flash-preview)
            **kwargs: Additional configuration options

        Raises:
            ConfigurationError: If the Gemini SDK is not installed
        """
        if not GEMINI_AVAILABLE:
            raise ConfigurationError(
                "google-genai package is not installed. "
                "Install it with: pip install google-genai"
            )

        if not api_key:
            raise ConfigurationError(
                "Google API key is required for Gemini API provider"
            )

        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        
        # Store configuration options for later use
        self.generation_config_dict = kwargs.get("generation_config", {})
        self.safety_settings = kwargs.get("safety_settings", None)

    def _build_config(self) -> Optional[types.GenerateContentConfig]:
        """
        Build GenerateContentConfig from stored settings.

        Returns:
            GenerateContentConfig object or None if no config
        """
        if not self.generation_config_dict and not self.safety_settings:
            return None

        config_kwargs: Dict[str, Any] = {}
        
        # Map old generation_config fields to new config
        if self.generation_config_dict:
            if isinstance(self.generation_config_dict, dict):
                # Direct mapping of common fields
                field_mapping = {
                    'max_output_tokens': 'max_output_tokens',
                    'temperature': 'temperature',
                    'top_p': 'top_p',
                    'top_k': 'top_k',
                    'stop_sequences': 'stop_sequences',
                    'response_mime_type': 'response_mime_type',
                }
                
                for old_key, new_key in field_mapping.items():
                    if old_key in self.generation_config_dict:
                        config_kwargs[new_key] = self.generation_config_dict[old_key]
            else:
                # If it's already a config object, extract its dict
                config_kwargs = self.generation_config_dict.__dict__.copy()
        
        # Add safety settings if provided
        if self.safety_settings:
            config_kwargs['safety_settings'] = self.safety_settings

        if config_kwargs:
            return types.GenerateContentConfig(**config_kwargs)
        return None

    def _create_response(
        self,
        gemini_response: Any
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
            # Extract text content
            content = gemini_response.text if hasattr(gemini_response, 'text') else str(gemini_response)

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

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=full_prompt,
                config=self._build_config()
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
            # Convert bytes to PIL Image objects
            from PIL import Image
            import io

            pil_images = []
            for img_data in images:
                pil_images.append(Image.open(io.BytesIO(img_data)))

            # Create content list with prompt and images
            content = [prompt]
            content.extend(pil_images)

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=content,
                config=self._build_config()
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

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=content,
                config=self._build_config()
            )

            return self._create_response(response)

        except Exception as e:
            raise LLMProviderError(
                f"Gemini API multimodal analysis failed: {e}"
            ) from e
