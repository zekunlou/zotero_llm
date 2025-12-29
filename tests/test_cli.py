"""Tests for CLI interface."""

import pytest
from click.testing import CliRunner

from zotero_llm.cli import cli


@pytest.fixture
def runner():
    """Create a CLI runner for testing."""
    return CliRunner()


def test_cli_help(runner):
    """Test that CLI shows help message."""
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Zotero LLM" in result.output
    assert "setup" in result.output
    assert "check-llm" in result.output
    assert "list-papers" in result.output
    assert "analyze" in result.output
    assert "interactive" in result.output


def test_setup_help(runner):
    """Test setup command help."""
    result = runner.invoke(cli, ["setup", "--help"])
    assert result.exit_code == 0
    assert "setup" in result.output.lower()
    assert "configuration" in result.output.lower()


def test_check_llm_help(runner):
    """Test check-llm command help."""
    result = runner.invoke(cli, ["check-llm", "--help"])
    assert result.exit_code == 0
    assert "llm" in result.output.lower()


def test_list_papers_help(runner):
    """Test list-papers command help."""
    result = runner.invoke(cli, ["list-papers", "--help"])
    assert result.exit_code == 0
    assert "papers" in result.output.lower()
    assert "--collection" in result.output
    assert "--limit" in result.output


def test_analyze_help(runner):
    """Test analyze command help."""
    result = runner.invoke(cli, ["analyze", "--help"])
    assert result.exit_code == 0
    assert "analyze" in result.output.lower()
    assert "PAPER_KEY" in result.output
    assert "--llm" in result.output
    assert "--task" in result.output
    assert "--use-ocr" in result.output
    assert "--save-file" in result.output
    assert "--no-note" in result.output


def test_interactive_help(runner):
    """Test interactive command help."""
    result = runner.invoke(cli, ["interactive", "--help"])
    assert result.exit_code == 0
    assert "interactive" in result.output.lower()


def test_plain_flag(runner):
    """Test that --plain flag is recognized."""
    result = runner.invoke(cli, ["--plain", "--help"])
    assert result.exit_code == 0
    # Help should still work with --plain flag
    assert "Zotero LLM" in result.output


def test_analyze_requires_llm(runner):
    """Test that analyze command requires --llm option."""
    result = runner.invoke(cli, ["analyze", "TEST123"])
    assert result.exit_code != 0
    assert "llm" in result.output.lower() or "required" in result.output.lower()


def test_analyze_llm_choices(runner):
    """Test that analyze command validates LLM choices."""
    result = runner.invoke(cli, ["analyze", "TEST123", "--llm", "invalid-llm"])
    assert result.exit_code != 0
    # Should show error about invalid choice


# Integration tests (require configuration)
# These tests are skipped if no configuration is available

@pytest.mark.integration
def test_check_llm_with_config(runner):
    """Test check-llm with valid configuration."""
    # This test requires a valid .env file
    result = runner.invoke(cli, ["check-llm"])
    # Should not crash, exit code depends on available LLM tools
    assert "Provider" in result.output or "Error" in result.output


@pytest.mark.integration
def test_list_papers_with_config(runner):
    """Test list-papers with valid configuration."""
    # This test requires a valid .env file and Zotero connection
    result = runner.invoke(cli, ["list-papers", "--limit", "5"])
    # Should not crash
    assert result.exit_code in [0, 1]  # 0 for success, 1 for config error


# Note: Full end-to-end tests would require:
# - Valid Zotero credentials
# - At least one LLM provider configured
# - Papers in the Zotero library
# These should be run separately in an integration test suite
