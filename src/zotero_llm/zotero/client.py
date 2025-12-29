"""Zotero API client wrapper using pyzotero library."""

import logging
from pathlib import Path
from typing import List, Optional, Dict, Any

from pyzotero import zotero
from pyzotero.zotero_errors import (
    HTTPError,
    InvalidItemFieldsError,
    ParamNotPassedError,
    ResourceNotFoundError,
    UserNotAuthorisedError,
)

from zotero_llm.config import Settings
from zotero_llm.utils.exceptions import ZoteroAPIError
from zotero_llm.zotero.models import Author, Metadata, Paper


logger = logging.getLogger(__name__)


class ZoteroClient:
    """
    Wrapper for Zotero API using pyzotero library.

    Provides methods to fetch papers, download attachments, add notes,
    and search the Zotero library.
    """

    def __init__(self, settings: Settings) -> None:
        """
        Initialize Zotero client with API credentials.

        Args:
            settings: Application settings containing Zotero credentials

        Raises:
            ZoteroAPIError: If credentials are invalid or initialization fails
        """
        try:
            self.settings = settings
            self.zot = zotero.Zotero(
                library_id=settings.zotero_library_id,
                library_type=settings.zotero_library_type,
                api_key=settings.zotero_api_key,
            )
            logger.info(
                f"Initialized Zotero client for {settings.zotero_library_type} "
                f"library {settings.zotero_library_id}"
            )
        except (ParamNotPassedError, UserNotAuthorisedError) as e:
            logger.error(f"Failed to initialize Zotero client: {e}")
            raise ZoteroAPIError(f"Invalid Zotero credentials: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error initializing Zotero client: {e}")
            raise ZoteroAPIError(f"Failed to initialize Zotero client: {e}") from e

    def get_papers(
        self, collection: Optional[str] = None, limit: int = 100
    ) -> List[Paper]:
        """
        Fetch papers from Zotero library.

        Args:
            collection: Optional collection key to filter papers
            limit: Maximum number of papers to fetch (default: 100)

        Returns:
            List of Paper objects

        Raises:
            ZoteroAPIError: If API request fails
        """
        try:
            if collection:
                logger.info(f"Fetching up to {limit} papers from collection {collection}")
                items = self.zot.collection_items(collection, limit=limit)
            else:
                logger.info(f"Fetching up to {limit} papers from library")
                items = self.zot.items(limit=limit)

            papers = []
            for item in items:
                # Only process regular items (not notes, attachments, etc.)
                if item.get("data", {}).get("itemType") in [
                    "journalArticle",
                    "conferencePaper",
                    "book",
                    "bookSection",
                    "preprint",
                    "thesis",
                    "report",
                ]:
                    try:
                        paper = self._parse_item(item)
                        papers.append(paper)
                    except Exception as e:
                        logger.warning(
                            f"Failed to parse item {item.get('key', 'unknown')}: {e}"
                        )
                        continue

            logger.info(f"Successfully fetched {len(papers)} papers")
            return papers

        except (HTTPError, ResourceNotFoundError) as e:
            logger.error(f"Zotero API error: {e}")
            raise ZoteroAPIError(f"Failed to fetch papers: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error fetching papers: {e}")
            raise ZoteroAPIError(f"Failed to fetch papers: {e}") from e

    def get_paper_by_id(self, item_key: str) -> Paper:
        """
        Get a specific paper by its Zotero item key.

        Args:
            item_key: Zotero item key

        Returns:
            Paper object

        Raises:
            ZoteroAPIError: If API request fails or item not found
        """
        try:
            logger.info(f"Fetching paper with key {item_key}")
            item = self.zot.item(item_key)
            paper = self._parse_item(item)
            logger.info(f"Successfully fetched paper: {paper.metadata.title}")
            return paper

        except ResourceNotFoundError as e:
            logger.error(f"Paper {item_key} not found")
            raise ZoteroAPIError(f"Paper {item_key} not found") from e
        except HTTPError as e:
            logger.error(f"Zotero API error: {e}")
            raise ZoteroAPIError(f"Failed to fetch paper {item_key}: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error fetching paper {item_key}: {e}")
            raise ZoteroAPIError(f"Failed to fetch paper {item_key}: {e}") from e

    def get_attachment(self, item_key: str, download_dir: Path) -> Optional[Path]:
        """
        Download PDF attachment for a paper.
        
        Supports both cloud storage and local WebDAV/linked files.

        Args:
            item_key: Zotero item key
            download_dir: Directory to save the PDF

        Returns:
            Path to downloaded PDF file, or None if no PDF found

        Raises:
            ZoteroAPIError: If API request fails
        """
        try:
            logger.info(f"Fetching attachments for item {item_key}")
            attachments = self.zot.children(item_key)

            # Find PDF attachment
            pdf_attachment = None
            for attachment in attachments:
                data = attachment.get("data", {})
                if data.get("itemType") == "attachment":
                    content_type = data.get("contentType", "")
                    if "pdf" in content_type.lower() or data.get("filename", "").lower().endswith(".pdf"):
                        pdf_attachment = attachment
                        break

            if not pdf_attachment:
                logger.info(f"No PDF attachment found for item {item_key}")
                return None

            attachment_key = pdf_attachment["key"]
            filename = pdf_attachment.get("data", {}).get("filename", f"{attachment_key}.pdf")
            
            # Try to download from Zotero cloud storage first
            try:
                # Create download directory if it doesn't exist
                download_dir.mkdir(parents=True, exist_ok=True)
                
                logger.info(f"Downloading PDF attachment {attachment_key} from Zotero cloud")
                
                # The file method downloads to the specified directory
                self.zot.file(attachment_key, destination=str(download_dir))
                
                file_path = download_dir / filename

                if file_path.exists():
                    logger.info(f"Successfully downloaded PDF to {file_path}")
                    return file_path
                else:
                    logger.warning(f"PDF download completed but file not found at {file_path}")
                    # Fall through to try local storage
                    
            except (ResourceNotFoundError, HTTPError) as e:
                logger.info(f"Cloud download failed: {e}. Trying local storage...")
                # Fall through to try local storage
            
            # Try local Zotero storage (for WebDAV or linked files)
            if self.settings.zotero_data_dir:
                # Expand ~ to home directory
                data_dir = self.settings.zotero_data_dir.expanduser()
                local_storage_path = data_dir / "storage" / attachment_key
                logger.info(f"Checking local storage: {local_storage_path}")
                
                if local_storage_path.exists() and local_storage_path.is_dir():
                    # Find PDF file in the attachment directory
                    pdf_files = list(local_storage_path.glob("*.pdf"))
                    if pdf_files:
                        local_pdf = pdf_files[0]
                        logger.info(f"Found local PDF: {local_pdf}")
                        
                        # Copy to download directory for consistency
                        download_dir.mkdir(parents=True, exist_ok=True)
                        dest_path = download_dir / filename
                        
                        import shutil
                        shutil.copy2(local_pdf, dest_path)
                        logger.info(f"Copied local PDF to {dest_path}")
                        return dest_path
                    else:
                        logger.warning(f"No PDF files found in {local_storage_path}")
                else:
                    logger.warning(f"Local storage path not found: {local_storage_path}")
            else:
                logger.info("Zotero data directory not configured. Set ZOTERO_DATA_DIR to enable local file access.")
            
            logger.warning(f"Could not download or find local PDF for item {item_key}")
            return None

        except ResourceNotFoundError as e:
            logger.error(f"Item {item_key} not found")
            raise ZoteroAPIError(f"Item {item_key} not found") from e
        except HTTPError as e:
            logger.error(f"Zotero API error downloading attachment: {e}")
            raise ZoteroAPIError(f"Failed to download attachment: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error downloading attachment for {item_key}: {e}")
            raise ZoteroAPIError(f"Failed to download attachment: {e}") from e

    def add_note(self, item_key: str, note_content: str) -> bool:
        """
        Add a note to a Zotero item.

        Args:
            item_key: Zotero item key to attach note to
            note_content: Content of the note (HTML format supported)

        Returns:
            True if note was added successfully

        Raises:
            ZoteroAPIError: If API request fails
        """
        try:
            logger.info(f"Adding note to item {item_key}")

            note = {
                "itemType": "note",
                "parentItem": item_key,
                "note": note_content,
            }

            result = self.zot.create_items([note])

            if result.get("success"):
                logger.info(f"Successfully added note to item {item_key}")
                return True
            else:
                logger.error(f"Failed to add note: {result}")
                raise ZoteroAPIError(f"Failed to add note: {result.get('failed', {})}")

        except (InvalidItemFieldsError, ResourceNotFoundError) as e:
            logger.error(f"Invalid request: {e}")
            raise ZoteroAPIError(f"Failed to add note: {e}") from e
        except HTTPError as e:
            logger.error(f"Zotero API error adding note: {e}")
            raise ZoteroAPIError(f"Failed to add note: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error adding note to {item_key}: {e}")
            raise ZoteroAPIError(f"Failed to add note: {e}") from e

    def search_papers(self, query: str, limit: int = 50) -> List[Paper]:
        """
        Search papers in Zotero library.

        Args:
            query: Search query string
            limit: Maximum number of results (default: 50)

        Returns:
            List of Paper objects matching the query

        Raises:
            ZoteroAPIError: If API request fails
        """
        try:
            logger.info(f"Searching for papers with query: {query}")

            # Use Zotero's search functionality
            items = self.zot.items(q=query, limit=limit)

            papers = []
            for item in items:
                # Only process regular items
                if item.get("data", {}).get("itemType") in [
                    "journalArticle",
                    "conferencePaper",
                    "book",
                    "bookSection",
                    "preprint",
                    "thesis",
                    "report",
                ]:
                    try:
                        paper = self._parse_item(item)
                        papers.append(paper)
                    except Exception as e:
                        logger.warning(
                            f"Failed to parse item {item.get('key', 'unknown')}: {e}"
                        )
                        continue

            logger.info(f"Found {len(papers)} papers matching query")
            return papers

        except HTTPError as e:
            logger.error(f"Zotero API error during search: {e}")
            raise ZoteroAPIError(f"Search failed: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error during search: {e}")
            raise ZoteroAPIError(f"Search failed: {e}") from e

    def _parse_item(self, item: Dict[str, Any]) -> Paper:
        """
        Parse a Zotero item dictionary into a Paper model.

        Args:
            item: Zotero item dictionary

        Returns:
            Paper object

        Raises:
            ValueError: If required fields are missing
        """
        data = item.get("data", {})

        # Extract item key
        item_key = item.get("key")
        if not item_key:
            raise ValueError("Item missing required 'key' field")

        # Extract version
        version = item.get("version")

        # Extract authors
        creators = data.get("creators", [])
        authors = []
        for creator in creators:
            # Handle different creator types
            if creator.get("creatorType") in ["author", "editor", "contributor"]:
                first_name = creator.get("firstName", "")
                last_name = creator.get("lastName", "")
                name = f"{first_name} {last_name}".strip()
                if not name:
                    name = creator.get("name", "")  # Single-field name

                authors.append(
                    Author(
                        name=name,
                        firstName=first_name,
                        lastName=last_name,
                    )
                )

        # Extract year from date
        year = None
        date_str = data.get("date", "")
        if date_str:
            # Try to extract year (first 4 digits)
            import re
            year_match = re.search(r"\d{4}", date_str)
            if year_match:
                try:
                    year = int(year_match.group())
                except ValueError:
                    pass

        # Extract tags
        tags = [tag.get("tag", "") for tag in data.get("tags", [])]

        # Extract collections
        collections = data.get("collections", [])

        # Create metadata
        metadata = Metadata(
            title=data.get("title", ""),
            authors=authors,
            year=year,
            journal=data.get("publicationTitle") or data.get("journalAbbreviation"),
            doi=data.get("DOI"),
            url=data.get("url"),
            abstract=data.get("abstractNote"),
            publication_title=data.get("publicationTitle"),
            volume=data.get("volume"),
            issue=data.get("issue"),
            pages=data.get("pages"),
            date=date_str,
            item_type=data.get("itemType"),
            publisher=data.get("publisher"),
            isbn=data.get("ISBN"),
            issn=data.get("ISSN"),
            tags=tags,
            collections=collections,
            extra=data.get("extra"),
        )

        # Check for attachments
        has_attachment = False
        try:
            # This is a lightweight check - we don't download the attachment here
            attachments = self.zot.children(item_key)
            for attachment in attachments:
                att_data = attachment.get("data", {})
                if att_data.get("itemType") == "attachment":
                    content_type = att_data.get("contentType", "")
                    if "pdf" in content_type.lower() or att_data.get("filename", "").lower().endswith(".pdf"):
                        has_attachment = True
                        break
        except Exception as e:
            logger.debug(f"Could not check attachments for item {item_key}: {e}")

        return Paper(
            key=item_key,
            metadata=metadata,
            has_attachment=has_attachment,
            version=version,
        )
