#!/usr/bin/env python
"""
Example script demonstrating how to use the zotero_llm CLI.

This script shows various ways to use the CLI commands programmatically
and from the command line.
"""

import subprocess
import sys
from pathlib import Path


def run_command(cmd: list[str]) -> tuple[int, str, str]:
    """
    Run a CLI command and return the result.

    Args:
        cmd: Command and arguments as a list

    Returns:
        Tuple of (exit_code, stdout, stderr)
    """
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )
    return result.returncode, result.stdout, result.stderr


def main() -> None:
    """Demonstrate CLI usage."""
    print("=" * 80)
    print("Zotero LLM CLI Examples")
    print("=" * 80)
    print()

    # Example 1: Setup
    print("1. Setup Configuration")
    print("-" * 80)
    print("Run this command to configure zotero-llm interactively:")
    print("  $ zotero-llm setup")
    print()

    # Example 2: Check LLM tools
    print("2. Check Available LLM Tools")
    print("-" * 80)
    print("Run this command to see which LLM providers are available:")
    print("  $ zotero-llm check-llm")
    print()
    print("Example output:")
    print("  ┌─────────────┬───────────────┬────────────────────┐")
    print("  │ Provider    │ Status        │ Notes              │")
    print("  ├─────────────┼───────────────┼────────────────────┤")
    print("  │ claude-code │ Available     │ CLI-based provider │")
    print("  │ gemini-cli  │ Not Available │ Install Gemini CLI │")
    print("  │ gemini-api  │ Available     │ API-based provider │")
    print("  └─────────────┴───────────────┴────────────────────┘")
    print()

    # Example 3: List papers
    print("3. List Papers")
    print("-" * 80)
    print("List recent papers from your Zotero library:")
    print("  $ zotero-llm list-papers --limit 10")
    print()
    print("List papers from a specific collection:")
    print("  $ zotero-llm list-papers --collection ABC123 --limit 20")
    print()
    print("Plain text output (for scripts):")
    print("  $ zotero-llm list-papers --plain")
    print()

    # Example 4: Analyze a paper
    print("4. Analyze a Paper")
    print("-" * 80)
    print("Basic analysis using Claude Code:")
    print("  $ zotero-llm analyze PAPER_KEY --llm claude-code")
    print()
    print("Summary analysis using Gemini API:")
    print("  $ zotero-llm analyze PAPER_KEY --llm gemini-api --task summary")
    print()
    print("Analysis with OCR and file saving:")
    print("  $ zotero-llm analyze PAPER_KEY --llm claude-code --use-ocr --save-file")
    print()
    print("Skip saving to Zotero note:")
    print("  $ zotero-llm analyze PAPER_KEY --llm gemini-api --no-note")
    print()

    # Example 5: Interactive mode
    print("5. Interactive Mode")
    print("-" * 80)
    print("Start interactive menu-driven interface:")
    print("  $ zotero-llm interactive")
    print()

    # Example 6: Analysis tasks
    print("6. Available Analysis Tasks")
    print("-" * 80)
    print("  --task comprehensive  : Full analysis of the paper (default)")
    print("  --task summary        : Concise summary")
    print("  --task concepts       : Key concepts and terms")
    print("  --task methodology    : Detailed methodology analysis")
    print("  --task figures        : Visual content analysis")
    print()

    # Example 7: Plain text mode
    print("7. Plain Text Mode")
    print("-" * 80)
    print("Use plain text output for scripting or non-TTY environments:")
    print("  $ zotero-llm list-papers --plain")
    print()
    print("Or set environment variable:")
    print("  $ export ZOTERO_LLM_PLAIN=1")
    print("  $ zotero-llm list-papers")
    print()

    # Example 8: Complete workflow
    print("8. Complete Workflow Example")
    print("-" * 80)
    print("# 1. Setup configuration")
    print("zotero-llm setup")
    print()
    print("# 2. Check available LLM tools")
    print("zotero-llm check-llm")
    print()
    print("# 3. List papers to find the one you want to analyze")
    print("zotero-llm list-papers --limit 20")
    print()
    print("# 4. Analyze a specific paper (replace ABC123 with actual key)")
    print("zotero-llm analyze ABC123 --llm claude-code --task comprehensive --save-file")
    print()

    # Example 9: Programmatic usage
    print("9. Programmatic Usage (Python)")
    print("-" * 80)
    print("You can also use the CLI programmatically from Python:")
    print()
    print("```python")
    print("from click.testing import CliRunner")
    print("from zotero_llm.cli import cli")
    print()
    print("runner = CliRunner()")
    print()
    print("# List papers")
    print("result = runner.invoke(cli, ['list-papers', '--limit', '10'])")
    print("print(result.output)")
    print()
    print("# Analyze a paper")
    print("result = runner.invoke(cli, [")
    print("    'analyze',")
    print("    'ABC123',")
    print("    '--llm', 'claude-code',")
    print("    '--task', 'summary'")
    print("])")
    print("print(result.output)")
    print("```")
    print()

    print("=" * 80)
    print("For more information, see the README.md file or run:")
    print("  $ zotero-llm --help")
    print("  $ zotero-llm COMMAND --help")
    print("=" * 80)


if __name__ == "__main__":
    main()
