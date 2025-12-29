"""Base class for CLI-based LLM providers."""

import json
import subprocess
from abc import abstractmethod
from typing import Dict, List, Optional

from zotero_llm.llm.base import BaseLLMProvider, LLMResponse
from zotero_llm.utils.exceptions import (
    CLINotFoundError,
    CLITimeoutError,
    LLMProviderError,
)


class CLIProvider(BaseLLMProvider):
    """
    Base class for LLM providers that use CLI tools.

    Handles common CLI operations including:
    - Executing CLI commands via subprocess
    - Handling stdin/stdout communication
    - Parsing JSON output
    - Error handling for CLI-specific errors
    """

    def __init__(self, cli_path: str, timeout: int = 300):
        """
        Initialize the CLI provider.

        Args:
            cli_path: Path to the CLI executable
            timeout: Command timeout in seconds (default: 300)
        """
        self.cli_path = cli_path
        self.timeout = timeout

    def _execute_command(
        self,
        args: List[str],
        stdin_data: Optional[str] = None
    ) -> Dict:
        """
        Execute a CLI command and return parsed JSON output.

        Args:
            args: Command line arguments (including the executable)
            stdin_data: Optional data to pass via stdin

        Returns:
            Parsed JSON response as a dictionary

        Raises:
            CLINotFoundError: If the CLI tool is not found
            CLITimeoutError: If the command times out
            LLMProviderError: If the command fails or output is invalid
        """
        try:
            result = subprocess.run(
                args,
                input=stdin_data,
                capture_output=True,
                text=True,
                check=True,
                timeout=self.timeout
            )

            # Parse JSON output
            try:
                response = json.loads(result.stdout)
                return response
            except json.JSONDecodeError:
                # If JSON parsing fails, assume plain text output
                # Return a simple dict with the content
                return {
                    "content": result.stdout.strip(),
                    "model": "unknown",
                    "usage": {}
                }

        except FileNotFoundError as e:
            raise CLINotFoundError(
                f"CLI tool not found: {args[0]}. "
                f"Please ensure it is installed and in your PATH."
            ) from e

        except subprocess.TimeoutExpired as e:
            raise CLITimeoutError(
                f"Command timed out after {self.timeout} seconds"
            ) from e

        except subprocess.CalledProcessError as e:
            raise LLMProviderError(
                f"CLI command failed with exit code {e.returncode}\n"
                f"Error: {e.stderr}"
            ) from e

    @abstractmethod
    def _build_text_command(self, text: str, prompt: str) -> List[str]:
        """
        Build the command for text analysis.

        Args:
            text: The text content to analyze
            prompt: The analysis prompt

        Returns:
            List of command arguments
        """
        pass

    @abstractmethod
    def _build_image_command(
        self,
        images: List[bytes],
        prompt: str
    ) -> List[str]:
        """
        Build the command for image analysis.

        Args:
            images: List of image data as bytes
            prompt: The analysis prompt

        Returns:
            List of command arguments
        """
        pass

    @abstractmethod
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
        pass

    @abstractmethod
    def _parse_response(self, response: Dict) -> LLMResponse:
        """
        Parse the CLI JSON response into an LLMResponse.

        Args:
            response: The parsed JSON response from the CLI

        Returns:
            LLMResponse object

        Raises:
            LLMProviderError: If the response format is invalid
        """
        pass
