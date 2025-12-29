"""Claude Code CLI provider implementation."""

import tempfile
from pathlib import Path
from typing import Dict, List

from zotero_llm.llm.base import LLMResponse
from zotero_llm.llm.cli_provider import CLIProvider
from zotero_llm.utils.exceptions import LLMProviderError


class ClaudeCodeProvider(CLIProvider):
    """
    LLM provider using the Claude Code CLI.

    Executes the claude CLI with JSON output format and handles
    image inputs by saving them to temporary files.
    """

    def __init__(self, cli_path: str = "claude", timeout: int = 300, model: str = None):
        """
        Initialize the Claude Code provider.

        Args:
            cli_path: Path to the claude CLI executable (default: "claude")
            timeout: Command timeout in seconds (default: 300)
            model: Model name (e.g., "claude-sonnet-4.5", "sonnet", "opus")
        """
        super().__init__(cli_path, timeout)
        self.model = model

    def _build_text_command(self, text: str, prompt: str) -> List[str]:
        """
        Build the command for text analysis.

        Args:
            text: The text content to analyze
            prompt: The analysis prompt

        Returns:
            List of command arguments
        """
        full_prompt = f"{prompt}\n\nText to analyze:\n{text}"
        cmd = [self.cli_path, "--print", "--output-format", "json"]
        if self.model:
            cmd.extend(["--model", self.model])
        cmd.append(full_prompt)
        return cmd

    def _build_image_command(
        self,
        images: List[bytes],
        prompt: str
    ) -> List[str]:
        """
        Build the command for image analysis.

        Claude Code accepts images via file paths in the prompt.

        Args:
            images: List of image data as bytes
            prompt: The analysis prompt

        Returns:
            List of command arguments
        """
        # Save images to temporary files and include paths in prompt
        image_paths = []
        for i, img_data in enumerate(images):
            tmp_file = tempfile.NamedTemporaryFile(
                suffix=f"_image_{i}.png",
                delete=False
            )
            tmp_file.write(img_data)
            tmp_file.close()
            image_paths.append(tmp_file.name)

        # Build prompt with image references
        full_prompt = f"{prompt}\n\nImages to analyze:\n"
        for path in image_paths:
            full_prompt += f"- {path}\n"

        cmd = [self.cli_path, "--print", "--output-format", "json"]
        if self.model:
            cmd.extend(["--model", self.model])
        cmd.append(full_prompt)
        return cmd

    def _build_multimodal_command(
        self,
        text: str,
        images: List[bytes],
        prompt: str
    ) -> List[str]:
        """
        Build the command for multimodal analysis.

        Args:
            text: The text content to analyze
            images: List of image data as bytes
            prompt: The analysis prompt

        Returns:
            List of command arguments
        """
        # Save images to temporary files
        image_paths = []
        for i, img_data in enumerate(images):
            tmp_file = tempfile.NamedTemporaryFile(
                suffix=f"_image_{i}.png",
                delete=False
            )
            tmp_file.write(img_data)
            tmp_file.close()
            image_paths.append(tmp_file.name)

        # Build comprehensive prompt
        full_prompt = f"{prompt}\n\n"
        full_prompt += f"Text content:\n{text}\n\n"
        full_prompt += "Images to analyze:\n"
        for path in image_paths:
            full_prompt += f"- {path}\n"

        return [
            self.cli_path,
            "--print",
            "--output-format",
            "json",
            full_prompt
        ]

    def _parse_response(self, response: Dict) -> LLMResponse:
        """
        Parse the Claude Code CLI JSON response.

        Args:
            response: The parsed JSON response from the CLI

        Returns:
            LLMResponse object

        Raises:
            LLMProviderError: If the response format is invalid
        """
        try:
            content = response.get("result", response.get("content", ""))
            model = response.get("model", "claude-sonnet-4.5")
            usage = response.get("usage", {
                "input_tokens": 0,
                "output_tokens": 0
            })
            metadata = {
                key: value
                for key, value in response.items()
                if key not in ["content", "model", "usage"]
            }

            return LLMResponse(
                content=content,
                model=model,
                usage=usage,
                metadata=metadata if metadata else None
            )

        except (KeyError, AttributeError) as e:
            raise LLMProviderError(
                f"Invalid response format from Claude Code CLI: {e}"
            ) from e

    def analyze_text(self, text: str, prompt: str) -> LLMResponse:
        """
        Analyze text content using Claude Code.

        Args:
            text: The text content to analyze
            prompt: The analysis prompt

        Returns:
            LLMResponse containing the analysis results

        Raises:
            LLMProviderError: If the analysis fails
        """
        cmd = self._build_text_command(text, prompt)
        response = self._execute_command(cmd)
        return self._parse_response(response)

    def analyze_images(self, images: List[bytes], prompt: str) -> LLMResponse:
        """
        Analyze image content using Claude Code.

        Args:
            images: List of image data as bytes
            prompt: The analysis prompt

        Returns:
            LLMResponse containing the analysis results

        Raises:
            LLMProviderError: If the analysis fails
        """
        cmd = self._build_image_command(images, prompt)
        response = self._execute_command(cmd)
        return self._parse_response(response)

    def analyze_multimodal(
        self,
        text: str,
        images: List[bytes],
        prompt: str
    ) -> LLMResponse:
        """
        Analyze both text and images using Claude Code.

        Args:
            text: The text content to analyze
            images: List of image data as bytes
            prompt: The analysis prompt

        Returns:
            LLMResponse containing the analysis results

        Raises:
            LLMProviderError: If the analysis fails
        """
        cmd = self._build_multimodal_command(text, images, prompt)
        response = self._execute_command(cmd)
        return self._parse_response(response)
