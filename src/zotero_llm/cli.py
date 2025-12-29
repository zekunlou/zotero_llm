"""CLI interface for zotero_llm using Click and Rich."""

import logging
import sys
from pathlib import Path
from typing import Optional

import click
from pydantic import ValidationError
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Confirm, Prompt
from rich.table import Table

from zotero_llm.config import Settings, get_settings, reset_settings
from zotero_llm.llm.factory import LLMFactory
from zotero_llm.llm.prompts import get_analysis_prompt
from zotero_llm.processors.pdf import PDFProcessor
from zotero_llm.utils.console import get_console, reset_console
from zotero_llm.utils.exceptions import (
    CLINotFoundError,
    ConfigurationError,
    LLMProviderError,
    PDFProcessingError,
    ZoteroAPIError,
)
from zotero_llm.zotero.client import ZoteroClient

# Configure logging
logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# Global context for passing settings and console
class CLIContext:
    """Context object for CLI commands."""

    def __init__(self) -> None:
        self.settings: Optional[Settings] = None
        self.console: Optional[Console] = None
        self.plain: bool = False


pass_context = click.make_pass_decorator(CLIContext, ensure=True)


@click.group()
@click.option(
    "--plain",
    is_flag=True,
    help="Use plain text output (no colors or formatting)",
)
@click.pass_context
def cli(ctx: click.Context, plain: bool) -> None:
    """
    Zotero LLM - Analyze academic papers using LLMs with Zotero integration.

    This tool allows you to fetch papers from your Zotero library and analyze
    them using various LLM providers (Claude, Gemini).
    """
    # Initialize context
    ctx.obj = CLIContext()
    ctx.obj.plain = plain

    # Initialize console with plain mode if requested
    if plain:
        reset_console()
    ctx.obj.console = get_console(force_plain=plain)


@cli.command()
@pass_context
def setup(ctx: CLIContext) -> None:
    """
    Interactive configuration wizard.

    Prompts for Zotero credentials and optional API keys,
    then creates a .env file with the configuration.
    """
    console = ctx.console
    console.print("\n[bold]Zotero LLM Configuration Setup[/bold]\n")

    console.print("This wizard will help you configure zotero_llm.\n")

    # Prompt for Zotero credentials
    console.print("[bold cyan]Zotero Configuration[/bold cyan]")

    library_id = Prompt.ask("Enter your Zotero library ID", console=console)

    library_type = Prompt.ask(
        "Enter library type",
        choices=["user", "group"],
        default="user",
        console=console,
    )

    api_key = Prompt.ask("Enter your Zotero API key", password=True, console=console)

    # Prompt for Google API key (optional)
    console.print("\n[bold cyan]LLM Configuration (Optional)[/bold cyan]")
    console.print("Google API key is only needed if you plan to use gemini-api provider.")

    has_google_key = Confirm.ask(
        "Do you have a Google API key to configure?", default=False, console=console
    )

    google_api_key = ""
    if has_google_key:
        google_api_key = Prompt.ask(
            "Enter your Google API key", password=True, console=console
        )

    # Create .env file
    env_path = Path.cwd() / ".env"

    env_content = f"""# Zotero Configuration
ZOTERO_LIBRARY_ID={library_id}
ZOTERO_LIBRARY_TYPE={library_type}
ZOTERO_API_KEY={api_key}
"""

    if google_api_key:
        env_content += f"""
# Google API Configuration
GOOGLE_API_KEY={google_api_key}
"""

    env_content += """
# CLI Tool Paths (optional - defaults to PATH)
# CLAUDE_CLI_PATH=claude
# GEMINI_CLI_PATH=gemini

# Application Settings
# OUTPUT_DIR=./output
# LOG_LEVEL=INFO
"""

    try:
        with open(env_path, "w") as f:
            f.write(env_content)

        console.print(
            f"\n[bold green]Configuration saved to {env_path}[/bold green]"
        )
        console.print("\nYou can now use zotero-llm commands.")

        # Test the configuration
        console.print("\n[bold]Testing configuration...[/bold]")
        try:
            reset_settings()
            settings = get_settings()
            console.print("[green]Configuration valid![/green]")

            # Check available LLM providers
            console.print("\nChecking available LLM providers...")
            availability = LLMFactory.list_available_providers(settings)

            if any(availability.values()):
                console.print("[green]At least one LLM provider is available.[/green]")
            else:
                console.print(
                    "[yellow]Warning: No LLM providers are currently available.[/yellow]"
                )
                console.print("Run 'zotero-llm check-llm' to see details.")

        except ValidationError as e:
            console.print(f"[red]Configuration error: {e}[/red]")
            sys.exit(1)

    except Exception as e:
        console.print(f"[red]Failed to save configuration: {e}[/red]")
        sys.exit(1)


@cli.command()
@pass_context
def check_llm(ctx: CLIContext) -> None:
    """
    Check which LLM tools are available.

    Verifies if Claude CLI, Gemini CLI, and Google API key are configured.
    Displays availability status in a table.
    """
    console = ctx.console

    try:
        settings = get_settings()
    except ValidationError:
        console.print(
            "[red]Error: Configuration not found or invalid.[/red]\n"
            "Please run 'zotero-llm setup' first."
        )
        sys.exit(1)

    availability = LLMFactory.list_available_providers(settings)

    if ctx.plain:
        # Plain text output
        console.print("LLM Provider Availability:")
        console.print("-" * 40)
        for provider, available in availability.items():
            status = "Available" if available else "Not Available"
            console.print(f"{provider}: {status}")
        console.print("-" * 40)

        # Exit code
        if any(availability.values()):
            console.print("\nAt least one LLM provider is available.")
            sys.exit(0)
        else:
            console.print("\nNo LLM providers are available.")
            sys.exit(1)

    else:
        # Rich formatted output
        table = Table(title="LLM Provider Availability")
        table.add_column("Provider", style="cyan", no_wrap=True)
        table.add_column("Status", style="bold")
        table.add_column("Notes")

        # Claude Code
        claude_available = availability["claude-code"]
        table.add_row(
            "claude-code",
            "[green]Available[/green]" if claude_available else "[red]Not Available[/red]",
            "CLI-based provider" if claude_available else "Install Claude CLI",
        )

        # Gemini CLI
        gemini_cli_available = availability["gemini-cli"]
        table.add_row(
            "gemini-cli",
            "[green]Available[/green]" if gemini_cli_available else "[red]Not Available[/red]",
            "CLI-based provider" if gemini_cli_available else "Install Gemini CLI",
        )

        # Gemini API
        gemini_api_available = availability["gemini-api"]
        table.add_row(
            "gemini-api",
            "[green]Available[/green]" if gemini_api_available else "[red]Not Available[/red]",
            "API-based provider" if gemini_api_available else "Set GOOGLE_API_KEY",
        )

        console.print(table)

        # Summary
        if any(availability.values()):
            console.print("\n[green]At least one LLM provider is available.[/green]")
            sys.exit(0)
        else:
            console.print("\n[red]No LLM providers are available.[/red]")
            console.print(
                "Please install at least one LLM CLI tool or configure an API key."
            )
            sys.exit(1)


@cli.command()
@click.option(
    "--collection",
    type=str,
    help="Filter by collection key",
)
@click.option(
    "--limit",
    type=int,
    default=10,
    help="Maximum number of papers to list (default: 10)",
)
@pass_context
def list_papers(ctx: CLIContext, collection: Optional[str], limit: int) -> None:
    """
    List papers from your Zotero library.

    Displays papers in a formatted table with title, authors, year, and PDF status.
    """
    console = ctx.console

    try:
        settings = get_settings()
    except ValidationError:
        console.print(
            "[red]Error: Configuration not found or invalid.[/red]\n"
            "Please run 'zotero-llm setup' first."
        )
        sys.exit(1)

    try:
        # Initialize Zotero client
        if not ctx.plain:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                progress.add_task("Connecting to Zotero...", total=None)
                zotero_client = ZoteroClient(settings)
        else:
            console.print("Connecting to Zotero...")
            zotero_client = ZoteroClient(settings)

        # Fetch papers
        if not ctx.plain:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                progress.add_task("Fetching papers...", total=None)
                papers = zotero_client.get_papers(collection=collection, limit=limit)
        else:
            console.print("Fetching papers...")
            papers = zotero_client.get_papers(collection=collection, limit=limit)

        if not papers:
            console.print("\n[yellow]No papers found in your library.[/yellow]")
            return

        if ctx.plain:
            # Plain text output
            console.print(f"\nFound {len(papers)} papers:\n")
            for paper in papers:
                authors_str = ", ".join([a.name for a in paper.metadata.authors[:3]])
                if len(paper.metadata.authors) > 3:
                    authors_str += " et al."

                year_str = str(paper.metadata.year) if paper.metadata.year else "N/A"
                pdf_str = "Yes" if paper.has_attachment else "No"

                console.print(f"Key: {paper.key}")
                console.print(f"Title: {paper.metadata.title}")
                console.print(f"Authors: {authors_str}")
                console.print(f"Year: {year_str}")
                console.print(f"Has PDF: {pdf_str}")
                console.print("-" * 80)

        else:
            # Rich table output
            table = Table(title=f"Papers from Zotero Library (showing {len(papers)} of {limit} max)")
            table.add_column("Key", style="cyan", no_wrap=True)
            table.add_column("Title", style="bold", max_width=50)
            table.add_column("Authors", max_width=30)
            table.add_column("Year", justify="center")
            table.add_column("PDF", justify="center")

            for paper in papers:
                # Format authors
                authors_str = ", ".join([a.name for a in paper.metadata.authors[:2]])
                if len(paper.metadata.authors) > 2:
                    authors_str += " et al."

                # Format year
                year_str = str(paper.metadata.year) if paper.metadata.year else "N/A"

                # PDF indicator
                pdf_indicator = "[green]Yes[/green]" if paper.has_attachment else "[red]No[/red]"

                table.add_row(
                    paper.key,
                    paper.metadata.title,
                    authors_str,
                    year_str,
                    pdf_indicator,
                )

            console.print("\n")
            console.print(table)

    except ZoteroAPIError as e:
        console.print(f"[red]Zotero API Error: {e}[/red]")
        console.print("Please check your credentials and network connection.")
        sys.exit(1)
    except Exception as e:
        sys.exit(1)


@cli.command()
@click.argument("query", type=str)
@click.option(
    "--limit",
    type=int,
    default=10,
    help="Maximum number of results (default: 10)",
)
@pass_context
def search(ctx: CLIContext, query: str, limit: int) -> None:
    """
    Search for papers by title or DOI in your Zotero library.

    QUERY is the search term (title keywords or DOI).

    Examples:

        zotero-llm search "machine learning"

        zotero-llm search "10.1038/nature12345"

        zotero-llm search "neural networks" --limit 20
    """
    console = ctx.console

    try:
        settings = get_settings()
    except ValidationError:
        console.print(
            "[red]Error: Configuration not found or invalid.[/red]\n"
            "Please run 'zotero-llm setup' first."
        )
        sys.exit(1)

    try:
        # Initialize Zotero client
        if not ctx.plain:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                progress.add_task("Connecting to Zotero...", total=None)
                zotero_client = ZoteroClient(settings)
        else:
            console.print("Connecting to Zotero...")
            zotero_client = ZoteroClient(settings)

        # Search papers
        if not ctx.plain:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                progress.add_task(f"Searching for '{query}'...", total=None)
                papers = zotero_client.search_papers(query, limit=limit)
        else:
            console.print(f"Searching for '{query}'...")
            papers = zotero_client.search_papers(query, limit=limit)

        if not papers:
            console.print(f"\n[yellow]No papers found matching '{query}'.[/yellow]")
            return

        if ctx.plain:
            # Plain text output
            console.print(f"\nFound {len(papers)} papers matching '{query}':\n")
            for paper in papers:
                authors_str = ", ".join([a.name for a in paper.metadata.authors[:3]])
                if len(paper.metadata.authors) > 3:
                    authors_str += " et al."

                year_str = str(paper.metadata.year) if paper.metadata.year else "N/A"
                pdf_str = "Yes" if paper.has_attachment else "No"
                doi_str = paper.metadata.doi if paper.metadata.doi else "N/A"

                console.print(f"Key: {paper.key}")
                console.print(f"Title: {paper.metadata.title}")
                console.print(f"Authors: {authors_str}")
                console.print(f"Year: {year_str}")
                console.print(f"DOI: {doi_str}")
                console.print(f"Has PDF: {pdf_str}")
                console.print("-" * 80)

        else:
            # Rich table output
            table = Table(title=f"Search Results for '{query}' (showing {len(papers)} of {limit} max)")
            table.add_column("Key", style="cyan", no_wrap=True)
            table.add_column("Title", style="bold", max_width=40)
            table.add_column("Authors", max_width=25)
            table.add_column("Year", justify="center")
            table.add_column("DOI", max_width=20)
            table.add_column("PDF", justify="center")

            for paper in papers:
                # Format authors
                authors_str = ", ".join([a.name for a in paper.metadata.authors[:2]])
                if len(paper.metadata.authors) > 2:
                    authors_str += " et al."

                # Format year
                year_str = str(paper.metadata.year) if paper.metadata.year else "N/A"

                # DOI
                doi_str = paper.metadata.doi if paper.metadata.doi else "N/A"

                # PDF indicator
                pdf_indicator = "[green]Yes[/green]" if paper.has_attachment else "[red]No[/red]"

                table.add_row(
                    paper.key,
                    paper.metadata.title,
                    authors_str,
                    year_str,
                    doi_str,
                    pdf_indicator,
                )

            console.print("\n")
            console.print(table)

    except ZoteroAPIError as e:
        console.print(f"[red]Zotero API Error: {e}[/red]")
        console.print("Please check your credentials and network connection.")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        logger.exception("Unexpected error during search")
        sys.exit(1)


@cli.command()
@click.argument("paper_key", type=str)
@pass_context
def check_paper(ctx: CLIContext, paper_key: str) -> None:
    """
    Display comprehensive paper information without LLM analysis.

    Shows metadata, PDF status, extracted text statistics, and image count.

    PAPER_KEY is the Zotero item key of the paper to check.

    Examples:

        zotero-llm check-paper ABC123

        zotero-llm check-paper XYZ789 --plain
    """
    console = ctx.console

    try:
        settings = get_settings()
    except ValidationError:
        console.print(
            "[red]Error: Configuration not found or invalid.[/red]\n"
            "Please run 'zotero-llm setup' first."
        )
        sys.exit(1)

    try:
        # Initialize Zotero client
        zotero_client = ZoteroClient(settings)

        # Get paper metadata
        if not ctx.plain:
            console.print(f"\n[bold]Checking paper {paper_key}[/bold]\n")
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                progress.add_task("Fetching paper metadata...", total=None)
                paper = zotero_client.get_paper_by_id(paper_key)
        else:
            console.print(f"Checking paper {paper_key}")
            console.print("Fetching paper metadata...")
            paper = zotero_client.get_paper_by_id(paper_key)

        # Display metadata
        if ctx.plain:
            console.print("\n" + "=" * 80)
            console.print("PAPER INFORMATION")
            console.print("=" * 80)
            console.print(f"\nKey: {paper.key}")
            console.print(f"Title: {paper.metadata.title}")
            console.print(f"Authors: {', '.join([a.name for a in paper.metadata.authors])}")
            console.print(f"Year: {paper.metadata.year or 'N/A'}")
            console.print(f"Journal: {paper.metadata.journal or 'N/A'}")
            console.print(f"DOI: {paper.metadata.doi or 'N/A'}")
            console.print(f"Item Type: {paper.metadata.item_type or 'N/A'}")
            if paper.metadata.abstract:
                console.print(f"\nAbstract:\n{paper.metadata.abstract}")
            if paper.metadata.tags:
                console.print(f"\nTags: {', '.join(paper.metadata.tags)}")
        else:
            # Create rich panel with metadata
            metadata_text = f"""[bold cyan]Title:[/bold cyan] {paper.metadata.title}

[bold cyan]Authors:[/bold cyan] {', '.join([a.name for a in paper.metadata.authors])}

[bold cyan]Year:[/bold cyan] {paper.metadata.year or 'N/A'}
[bold cyan]Journal:[/bold cyan] {paper.metadata.journal or 'N/A'}
[bold cyan]DOI:[/bold cyan] {paper.metadata.doi or 'N/A'}
[bold cyan]Item Type:[/bold cyan] {paper.metadata.item_type or 'N/A'}"""

            if paper.metadata.abstract:
                metadata_text += f"\n\n[bold cyan]Abstract:[/bold cyan]\n{paper.metadata.abstract}"

            if paper.metadata.tags:
                metadata_text += f"\n\n[bold cyan]Tags:[/bold cyan] {', '.join(paper.metadata.tags)}"

            console.print(Panel(
                metadata_text,
                title=f"[bold]Paper Information: {paper.key}[/bold]",
                border_style="cyan",
                padding=(1, 2),
            ))

        # Check PDF and extract information
        if not paper.has_attachment:
            console.print("\n[yellow]No PDF attachment found.[/yellow]")
            return

        # Download PDF
        download_dir = settings.output_dir / "pdfs"
        if not ctx.plain:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                progress.add_task("Downloading PDF...", total=None)
                pdf_path = zotero_client.get_attachment(paper_key, download_dir)
        else:
            console.print("\nDownloading PDF...")
            pdf_path = zotero_client.get_attachment(paper_key, download_dir)

        if not pdf_path:
            console.print("[red]Failed to download PDF.[/red]")
            return

        # Extract text and images
        if not ctx.plain:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                progress.add_task("Extracting content from PDF...", total=None)
                with PDFProcessor(pdf_path) as processor:
                    text = processor.extract_text()
                    metadata = processor.get_metadata()
                    num_pages = metadata.get('page_count', 0)
                    # Try to count images
                    try:
                        images = processor.extract_images()
                        num_images = len(images)
                    except:
                        num_images = 0
        else:
            console.print("Extracting content from PDF...")
            with PDFProcessor(pdf_path) as processor:
                text = processor.extract_text()
                metadata = processor.get_metadata()
                num_pages = metadata.get('page_count', 0)
                try:
                    images = processor.extract_images()
                    num_images = len(images)
                except:
                    num_images = 0

        # Calculate statistics
        char_count = len(text)
        word_count = len(text.split())
        line_count = len(text.splitlines())

        # Display PDF information
        if ctx.plain:
            console.print("\n" + "-" * 80)
            console.print("PDF CONTENT SUMMARY")
            console.print("-" * 80)
            console.print(f"PDF Path: {pdf_path}")
            console.print(f"Pages: {num_pages}")
            console.print(f"Characters: {char_count:,}")
            console.print(f"Words: {word_count:,}")
            console.print(f"Lines: {line_count:,}")
            console.print(f"Images: {num_images}")
            console.print("\nText Preview (first 500 characters):")
            console.print("-" * 80)
            console.print(text[:500].strip())
            if char_count > 500:
                console.print("\n[... truncated ...]")
            console.print("\n" + "=" * 80)
        else:
            # Create statistics table
            stats_table = Table(show_header=False, box=None)
            stats_table.add_column("Metric", style="cyan bold")
            stats_table.add_column("Value", style="white")

            stats_table.add_row("PDF Path", str(pdf_path))
            stats_table.add_row("Pages", str(num_pages))
            stats_table.add_row("Characters", f"{char_count:,}")
            stats_table.add_row("Words", f"{word_count:,}")
            stats_table.add_row("Lines", f"{line_count:,}")
            stats_table.add_row("Images", str(num_images))

            console.print("\n")
            console.print(Panel(
                stats_table,
                title="[bold]PDF Content Summary[/bold]",
                border_style="green",
                padding=(1, 2),
            ))

            # Show text preview
            preview = text[:500].strip()
            if char_count > 500:
                preview += "\n\n[dim][... truncated ...][/dim]"

            console.print(Panel(
                preview,
                title="[bold]Text Preview[/bold]",
                border_style="yellow",
                padding=(1, 2),
            ))

        console.print("\n[bold green]Paper check complete![/bold green]\n")

    except ZoteroAPIError as e:
        console.print(f"[red]Zotero API Error: {e}[/red]")
        console.print("Please check your credentials and network connection.")
        sys.exit(1)
    except PDFProcessingError as e:
        console.print(f"[red]PDF Processing Error: {e}[/red]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        logger.exception("Unexpected error during paper check")
        sys.exit(1)




@cli.command()
@click.argument("paper_key", type=str)
@click.option(
    "--llm",
    type=click.Choice(["claude-code", "gemini-cli", "gemini-api"], case_sensitive=False),
    required=True,
    help="LLM provider to use for analysis",
)
@click.option(
    "--task",
    type=str,
    default="comprehensive",
    help="Analysis task type (comprehensive, summary, concepts, methodology, figures)",
)
@click.option(
    "--use-ocr",
    is_flag=True,
    help="Enable OCR for scanned PDFs",
)
@click.option(
    "--save-file",
    is_flag=True,
    help="Save analysis to a file",
)
@click.option(
    "--no-note",
    is_flag=True,
    help="Don't save analysis as a Zotero note",
)
@pass_context
def analyze(
    ctx: CLIContext,
    paper_key: str,
    llm: str,
    task: str,
    use_ocr: bool,
    save_file: bool,
    no_note: bool,
) -> None:
    """
    Analyze a paper using an LLM.

    PAPER_KEY is the Zotero item key of the paper to analyze.

    Examples:

        zotero-llm analyze ABC123 --llm claude-code

        zotero-llm analyze XYZ789 --llm gemini-api --task summary

        zotero-llm analyze DEF456 --llm gemini-cli --use-ocr --save-file
    """
    console = ctx.console

    try:
        settings = get_settings()
    except ValidationError:
        console.print(
            "[red]Error: Configuration not found or invalid.[/red]\n"
            "Please run 'zotero-llm setup' first."
        )
        sys.exit(1)

    try:
        # Initialize clients
        if not ctx.plain:
            console.print(f"\n[bold]Analyzing paper {paper_key}[/bold]\n")

        # Initialize Zotero client
        zotero_client = ZoteroClient(settings)

        # Get paper metadata
        if not ctx.plain:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                progress.add_task("Fetching paper metadata...", total=None)
                paper = zotero_client.get_paper_by_id(paper_key)
        else:
            console.print("Fetching paper metadata...")
            paper = zotero_client.get_paper_by_id(paper_key)

        console.print(f"Title: {paper.metadata.title}")
        console.print(f"Authors: {', '.join([a.name for a in paper.metadata.authors[:3]])}")
        console.print(f"Year: {paper.metadata.year or 'N/A'}\n")

        # Check if paper has PDF
        if not paper.has_attachment:
            console.print("[red]Error: This paper does not have a PDF attachment.[/red]")
            sys.exit(1)

        # Download PDF
        download_dir = settings.output_dir / "pdfs"
        if not ctx.plain:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                progress.add_task("Downloading PDF...", total=None)
                pdf_path = zotero_client.get_attachment(paper_key, download_dir)
        else:
            console.print("Downloading PDF...")
            pdf_path = zotero_client.get_attachment(paper_key, download_dir)

        if not pdf_path:
            console.print("[red]Error: Failed to download PDF.[/red]")
            sys.exit(1)

        console.print(f"PDF downloaded to: {pdf_path}\n")

        # Extract text from PDF
        if not ctx.plain:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                progress.add_task("Extracting text from PDF...", total=None)
                with PDFProcessor(pdf_path) as processor:
                    text = processor.extract_text(use_ocr=use_ocr)
        else:
            console.print("Extracting text from PDF...")
            with PDFProcessor(pdf_path) as processor:
                text = processor.extract_text(use_ocr=use_ocr)

        if not text.strip():
            console.print(
                "[yellow]Warning: No text extracted from PDF. "
                "The document may be scanned. Try using --use-ocr flag.[/yellow]"
            )
            sys.exit(1)

        console.print(f"Extracted {len(text)} characters from PDF\n")
        
        # Clean text to remove null bytes that cause subprocess errors
        text = text.replace('\x00', '')  # Remove null bytes
        text = ''.join(char for char in text if char.isprintable() or char in '\n\t\r ')
        
        # Initialize LLM provider
        try:
            llm_provider = LLMFactory.create(llm, settings)
        except ConfigurationError as e:
            console.print(f"[red]LLM Configuration Error: {e}[/red]")
            console.print("Run 'zotero-llm check-llm' to see available providers.")
            sys.exit(1)

        # Get analysis prompt
        prompt = get_analysis_prompt(task=task)

        # Perform analysis
        if not ctx.plain:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                progress.add_task(f"Analyzing with {llm}...", total=None)
                response = llm_provider.analyze_text(text, prompt)
        else:
            console.print(f"Analyzing with {llm}...")
            response = llm_provider.analyze_text(text, prompt)

        analysis = response.content

        # Display analysis
        if ctx.plain:
            console.print("\n" + "=" * 80)
            console.print("ANALYSIS RESULT")
            console.print("=" * 80 + "\n")
            console.print(analysis)
            console.print("\n" + "=" * 80 + "\n")
        else:
            console.print("\n")
            console.print(
                Panel(
                    analysis,
                    title=f"[bold]Analysis Result ({llm})[/bold]",
                    border_style="green",
                    padding=(1, 2),
                )
            )

        # Save to file if requested
        if save_file:
            output_file = settings.output_dir / f"{paper_key}_analysis.txt"
            settings.output_dir.mkdir(parents=True, exist_ok=True)

            with open(output_file, "w") as f:
                f.write(f"Paper: {paper.metadata.title}\n")
                f.write(f"Authors: {', '.join([a.name for a in paper.metadata.authors])}\n")
                f.write(f"Year: {paper.metadata.year or 'N/A'}\n")
                f.write(f"Analysis Task: {task}\n")
                f.write(f"LLM Provider: {llm}\n")
                f.write(f"Model: {response.model}\n")
                f.write("\n" + "=" * 80 + "\n\n")
                f.write(analysis)

            console.print(f"\n[green]Analysis saved to: {output_file}[/green]")

        # Save to Zotero note if requested
        if not no_note:
            if not ctx.plain:
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console,
                ) as progress:
                    progress.add_task("Saving to Zotero note...", total=None)
                    note_html = f"<h2>LLM Analysis ({task})</h2>"
                    note_html += f"<p><strong>Provider:</strong> {llm}</p>"
                    note_html += f"<p><strong>Model:</strong> {response.model}</p>"
                    note_html += f"<hr/><pre>{analysis}</pre>"
                    zotero_client.add_note(paper_key, note_html)
            else:
                console.print("Saving to Zotero note...")
                note_html = f"<h2>LLM Analysis ({task})</h2>"
                note_html += f"<p><strong>Provider:</strong> {llm}</p>"
                note_html += f"<p><strong>Model:</strong> {response.model}</p>"
                note_html += f"<hr/><pre>{analysis}</pre>"
                zotero_client.add_note(paper_key, note_html)

            console.print("[green]Analysis saved as Zotero note[/green]")

        console.print("\n[bold green]Analysis complete![/bold green]\n")

    except ZoteroAPIError as e:
        console.print(f"[red]Zotero API Error: {e}[/red]")
        console.print("Please check your credentials and network connection.")
        sys.exit(1)
    except PDFProcessingError as e:
        console.print(f"[red]PDF Processing Error: {e}[/red]")
        if not use_ocr:
            console.print("[yellow]Tip: Try using --use-ocr for scanned PDFs[/yellow]")
        sys.exit(1)
    except LLMProviderError as e:
        console.print(f"[red]LLM Provider Error: {e}[/red]")
        console.print("Please check that the LLM tool is properly installed and configured.")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        logger.exception("Unexpected error during analysis")
        sys.exit(1)


@cli.command()
@pass_context
def interactive(ctx: CLIContext) -> None:
    """
    Interactive mode with menu-driven interface.

    Provides a user-friendly menu for common operations.
    """
    console = ctx.console

    try:
        settings = get_settings()
    except ValidationError:
        console.print(
            "[red]Error: Configuration not found or invalid.[/red]\n"
            "Please run 'zotero-llm setup' first."
        )
        sys.exit(1)

    while True:
        console.print("\n[bold cyan]Zotero LLM - Interactive Mode[/bold cyan]\n")
        console.print("1. List papers")
        console.print("2. Analyze paper")
        console.print("3. Check LLM tools")
        console.print("4. Exit\n")

        choice = Prompt.ask(
            "Select an option",
            choices=["1", "2", "3", "4"],
            console=console,
        )

        if choice == "1":
            # List papers
            limit = Prompt.ask(
                "How many papers to list?",
                default="10",
                console=console,
            )
            try:
                limit = int(limit)
            except ValueError:
                limit = 10

            # Invoke list-papers command programmatically
            ctx_click = click.Context(list_papers)
            ctx_click.obj = ctx
            ctx_click.invoke(list_papers, collection=None, limit=limit)

        elif choice == "2":
            # Analyze paper
            paper_key = Prompt.ask("Enter paper key", console=console)

            # Check available LLM providers
            availability = LLMFactory.list_available_providers(settings)
            available_providers = [k for k, v in availability.items() if v]

            if not available_providers:
                console.print(
                    "[red]No LLM providers are available.[/red]\n"
                    "Please install at least one LLM tool or configure an API key."
                )
                continue

            llm = Prompt.ask(
                "Select LLM provider",
                choices=available_providers,
                default=available_providers[0],
                console=console,
            )

            task = Prompt.ask(
                "Select analysis task",
                choices=["comprehensive", "summary", "concepts", "methodology", "figures"],
                default="comprehensive",
                console=console,
            )

            use_ocr = Confirm.ask("Enable OCR for scanned PDFs?", default=False, console=console)
            save_file = Confirm.ask("Save analysis to file?", default=False, console=console)
            no_note = not Confirm.ask("Save as Zotero note?", default=True, console=console)

            # Invoke analyze command
            ctx_click = click.Context(analyze)
            ctx_click.obj = ctx
            ctx_click.invoke(
                analyze,
                paper_key=paper_key,
                llm=llm,
                task=task,
                use_ocr=use_ocr,
                save_file=save_file,
                no_note=no_note,
            )

        elif choice == "3":
            # Check LLM tools
            ctx_click = click.Context(check_llm)
            ctx_click.obj = ctx
            ctx_click.invoke(check_llm)

        elif choice == "4":
            # Exit
            console.print("\n[bold]Goodbye![/bold]\n")
            break


def main() -> None:
    """
    Entry point for the CLI.

    This function is called when the user runs the 'zotero-llm' command.
    """
    try:
        cli()
    except KeyboardInterrupt:
        console = get_console()
        console.print("\n\n[yellow]Operation cancelled by user.[/yellow]\n")
        sys.exit(130)
    except Exception as e:
        console = get_console()
        console.print(f"\n[red]Fatal error: {e}[/red]\n")
        logger.exception("Fatal error in CLI")
        sys.exit(1)


if __name__ == "__main__":
    main()
