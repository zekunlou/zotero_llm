# Adding Model Selection to CLI Providers

## Summary
Add `--model` flag to `analyze` command to override model selection for CLI providers.

## Files to Update

### 1. `/src/zotero_llm/llm/claude_code.py`
Already partially updated. Need to update multimodal method:

```python
# Line ~124-130, change from:
return [
    self.cli_path,
    "--print",
    "--output-format",
    "json",
    full_prompt
]

# To:
cmd = [self.cli_path, "--print", "--output-format", "json"]
if self.model:
    cmd.extend(["--model", self.model])
cmd.append(full_prompt)
return cmd
```

### 2. `/src/zotero_llm/llm/gemini_cli.py`
Add model parameter and update all command builders:

```python
# In __init__ (line ~20):
def __init__(self, cli_path: str = "gemini", timeout: int = 300, model: str = None):
    """
    Initialize the Gemini CLI provider.
    
    Args:
        cli_path: Path to the gemini CLI executable (default: "gemini")
        timeout: Command timeout in seconds (default: 300)
        model: Model name (e.g., "gem

ini-3-flash-preview", "gemini-2.0-flash-exp")
    """
    super().__init__(cli_path, timeout)
    self.model = model

# In all three _build_*_command methods, change:
return [
    self.cli_path,
    full_prompt
]

# To:
cmd = [self.cli_path]
if self.model:
    cmd.extend(["--model", self.model])
cmd.append(full_prompt)
return cmd
```

### 3. `/src/zotero_llm/llm/factory.py`
Update factory to pass model from settings OR command line:

```python
# _create_claude_code method (line ~76):
@staticmethod
def _create_claude_code(settings: Settings, model: str = None) -> ClaudeCodeProvider:
    cli_path = settings.claude_cli_path
    if not LLMFactory._check_cli_available(cli_path):
        raise ConfigurationError(...)
    
    # Use command line model if provided, otherwise use settings
    model_to_use = model or settings.claude_model
    return ClaudeCodeProvider(cli_path=cli_path, model=model_to_use)

# _create_gemini_cli method (line ~100):
@staticmethod
def _create_gemini_cli(settings: Settings, model: str = None) -> GeminiCLIProvider:
    cli_path = settings.gemini_cli_path
    if not LLMFactory._check_cli_available(cli_path):
        raise ConfigurationError(...)
    
    model_to_use = model or settings.gemini_cli_model
    return GeminiCLIProvider(cli_path=cli_path, model=model_to_use)

# _create_gemini_api method (line ~124): Already has model support

# Update create() method signature (line ~42):
@staticmethod
def create(provider_name: str, settings: Settings, model: str = None) -> BaseLLMProvider:
    # Pass model to individual create methods
    if provider_name == "claude-code":
        return LLMFactory._create_claude_code(settings, model)
    elif provider_name == "gemini-cli":
        return LLMFactory._create_gemini_cli(settings, model)
    elif provider_name == "gemini-api":
        model_to_use = model or settings.gemini_api_model
        return LLMFactory._create_gemini_api(settings, model_to_use)
```

### 4. `/src/zotero_llm/cli.py`
Add `--model` option to `analyze` command:

```python
# In analyze command (line ~380):
@cli.command()
@click.argument("paper_key")
@click.option("--llm", required=True, help="LLM provider to use")
@click.option("--task", default="comprehensive", help="Analysis task type")
@click.option("--model", default=None, help="Override LLM model (e.g., 'claude-sonnet-4.5', 'gemini-3-flash-preview')")
@click.option("--save-file", is_flag=True, help="Save analysis to file")
@click.option("--no-note", is_flag=True, help="Don't save to Zotero note")
@click.pass_context
def analyze(ctx, paper_key, llm, task, model, save_file, no_note):
    """Analyze a paper using an LLM."""
    # ... existing code ...
    
    # When creating LLM provider:
    llm_provider = LLMFactory.create(llm, settings, model=model)
```

## Testing
```bash
# Test with custom models
zotero-llm analyze PAPER_KEY --llm claude-code --model sonnet
zotero-llm analyze PAPER_KEY --llm gemini-cli --model gemini-2.0-flash-exp
zotero-llm analyze PAPER_KEY --llm gemini-api --model gemini-3-flash-preview

# Test fallback to .env defaults
zotero-llm analyze PAPER_KEY --llm claude-code  # Uses CLAUDE_MODEL from .env
```
