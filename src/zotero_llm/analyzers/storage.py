"""Storage utilities for saving analysis results."""

import logging
from pathlib import Path
from typing import Any, Dict

from zotero_llm.utils.exceptions import StorageError, ZoteroAPIError
from zotero_llm.zotero.client import ZoteroClient
from zotero_llm.analyzers.models import AnalysisResult


logger = logging.getLogger(__name__)


def save_to_zotero_note(
    client: ZoteroClient,
    paper_key: str,
    analysis: str,
    format: str = "html"
) -> bool:
    """
    Save analysis as a Zotero note attached to a paper.

    Args:
        client: Initialized ZoteroClient instance
        paper_key: Zotero item key to attach the note to
        analysis: Analysis content to save
        format: Format of the analysis ('html' or 'text')

    Returns:
        True if the note was saved successfully

    Raises:
        StorageError: If saving the note fails
    """
    try:
        logger.info(f"Saving analysis as Zotero note for paper {paper_key}")

        # Prepare the note content
        if format == "html":
            note_content = analysis
        else:
            # Convert plain text to HTML
            note_content = f"<pre>{_html_escape(analysis)}</pre>"

        # Add note to Zotero
        success = client.add_note(paper_key, note_content)

        if success:
            logger.info(f"Successfully saved note to Zotero for paper {paper_key}")
            return True
        else:
            raise StorageError(f"Failed to save note to Zotero for paper {paper_key}")

    except ZoteroAPIError as e:
        logger.error(f"Zotero API error saving note: {e}")
        raise StorageError(f"Failed to save note to Zotero: {e}") from e
    except Exception as e:
        logger.error(f"Unexpected error saving note to Zotero: {e}")
        raise StorageError(f"Failed to save note to Zotero: {e}") from e


def save_to_file(
    output_dir: Path,
    paper_key: str,
    analysis: str,
    format: str = "md"
) -> Path:
    """
    Save analysis to a file.

    Args:
        output_dir: Directory to save the file in
        paper_key: Paper key to use in the filename
        analysis: Analysis content to save
        format: File format ('md' for markdown, 'txt' for plain text, 'html' for HTML)

    Returns:
        Path to the saved file

    Raises:
        StorageError: If saving the file fails
    """
    try:
        # Create output directory if it doesn't exist
        output_dir.mkdir(parents=True, exist_ok=True)

        # Determine file extension
        if format not in ["md", "txt", "html"]:
            logger.warning(f"Unknown format '{format}', defaulting to 'md'")
            format = "md"

        # Create filename
        filename = f"{paper_key}_analysis.{format}"
        file_path = output_dir / filename

        logger.info(f"Saving analysis to file: {file_path}")

        # Write the file
        file_path.write_text(analysis, encoding="utf-8")

        logger.info(f"Successfully saved analysis to {file_path}")
        return file_path

    except OSError as e:
        logger.error(f"File system error saving analysis: {e}")
        raise StorageError(f"Failed to save analysis to file: {e}") from e
    except Exception as e:
        logger.error(f"Unexpected error saving analysis to file: {e}")
        raise StorageError(f"Failed to save analysis to file: {e}") from e


def save_analysis_result(
    result: AnalysisResult,
    output_dir: Path,
    save_to_zotero: bool = True,
    zotero_client: ZoteroClient = None
) -> Dict[str, Any]:
    """
    Save analysis result to both Zotero and file system.

    Args:
        result: AnalysisResult to save
        output_dir: Directory to save files in
        save_to_zotero: Whether to save as a Zotero note (default: True)
        zotero_client: ZoteroClient instance (required if save_to_zotero is True)

    Returns:
        Dictionary with save status:
            {
                "zotero_saved": bool,
                "file_saved": bool,
                "file_path": Optional[Path],
                "errors": List[str]
            }

    Raises:
        StorageError: If both save methods fail
        ValueError: If save_to_zotero is True but zotero_client is None
    """
    save_status = {
        "zotero_saved": False,
        "file_saved": False,
        "file_path": None,
        "errors": []
    }

    # Validate inputs
    if save_to_zotero and zotero_client is None:
        raise ValueError("zotero_client is required when save_to_zotero is True")

    # Save to Zotero if requested
    if save_to_zotero and zotero_client:
        try:
            html_content = result.to_html()
            success = save_to_zotero_note(
                client=zotero_client,
                paper_key=result.paper.key,
                analysis=html_content,
                format="html"
            )
            save_status["zotero_saved"] = success
            logger.info("Successfully saved analysis to Zotero")
        except StorageError as e:
            logger.warning(f"Failed to save to Zotero: {e}")
            save_status["errors"].append(f"Zotero save failed: {str(e)}")
        except Exception as e:
            logger.warning(f"Unexpected error saving to Zotero: {e}")
            save_status["errors"].append(f"Zotero save error: {str(e)}")

    # Save to file
    try:
        markdown_content = result.to_markdown()
        file_path = save_to_file(
            output_dir=output_dir,
            paper_key=result.paper.key,
            analysis=markdown_content,
            format="md"
        )
        save_status["file_saved"] = True
        save_status["file_path"] = file_path
        logger.info(f"Successfully saved analysis to file: {file_path}")
    except StorageError as e:
        logger.warning(f"Failed to save to file: {e}")
        save_status["errors"].append(f"File save failed: {str(e)}")
    except Exception as e:
        logger.warning(f"Unexpected error saving to file: {e}")
        save_status["errors"].append(f"File save error: {str(e)}")

    # If both methods failed, raise an error
    if not save_status["zotero_saved"] and not save_status["file_saved"]:
        error_msg = "Failed to save analysis to both Zotero and file system"
        logger.error(error_msg)
        raise StorageError(
            f"{error_msg}. Errors: {'; '.join(save_status['errors'])}"
        )

    # Log summary
    if save_status["errors"]:
        logger.warning(
            f"Analysis saved with some errors: {'; '.join(save_status['errors'])}"
        )
    else:
        logger.info("Analysis saved successfully to all requested destinations")

    return save_status


def _html_escape(text: str) -> str:
    """
    Escape HTML special characters.

    Args:
        text: Text to escape

    Returns:
        HTML-escaped text
    """
    if not text:
        return ""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )
