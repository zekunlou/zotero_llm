"""Console output utilities with Rich and plain text fallback."""

import sys
import os
from typing import Optional
from rich.console import Console


_console_instance: Optional[Console] = None


def get_console(force_plain: bool = False) -> Console:
    """
    Get a Console instance with automatic TTY detection.

    Args:
        force_plain: If True, force plain text output

    Returns:
        Console instance configured for rich or plain output

    Note:
        Console automatically detects if output is a TTY and adjusts:
        - TTY: Full rich formatting with colors, styles, etc.
        - Non-TTY (pipe/redirect): Plain text output

        You can override with:
        - force_plain=True parameter
        - ZOTERO_LLM_PLAIN=1 environment variable
    """
    global _console_instance

    if _console_instance is None:
        # Check environment variable
        env_plain = os.getenv("ZOTERO_LLM_PLAIN", "0") == "1"

        # Determine if we should use plain output
        use_plain = force_plain or env_plain

        # Create console with appropriate settings
        if use_plain:
            # Force plain mode - no colors, no markup
            _console_instance = Console(
                force_terminal=False,
                force_interactive=False,
                no_color=True,
                markup=False,
                emoji=False
            )
        else:
            # Auto-detect mode - Rich will handle TTY detection
            _console_instance = Console()

    return _console_instance


def reset_console() -> None:
    """Reset the global console instance."""
    global _console_instance
    _console_instance = None


def is_tty() -> bool:
    """Check if stdout is a TTY."""
    return sys.stdout.isatty()


def print_plain(text: str) -> None:
    """Print plain text without any formatting."""
    print(text)


def print_rich(text: str, **kwargs) -> None:
    """Print text using Rich console."""
    console = get_console()
    console.print(text, **kwargs)
