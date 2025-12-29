"""Pydantic data models for Zotero items and metadata."""

from pathlib import Path
from typing import Optional, List
from pydantic import BaseModel, Field


class Author(BaseModel):
    """
    Represents an author of a paper.

    Attributes:
        name: Full name of the author
        firstName: Author's first name
        lastName: Author's last name
    """

    name: str = Field(..., description="Full name of the author")
    firstName: str = Field(default="", description="Author's first name")
    lastName: str = Field(default="", description="Author's last name")


class Metadata(BaseModel):
    """
    Metadata for an academic paper.

    Attributes:
        title: Paper title
        authors: List of paper authors
        year: Publication year
        journal: Journal name
        doi: Digital Object Identifier
        url: URL to the paper
        abstract: Paper abstract
        publication_title: Publication title (journal, conference, etc.)
        volume: Journal volume
        issue: Journal issue
        pages: Page range
        date: Full publication date
        item_type: Type of item (journalArticle, conferencePaper, etc.)
        publisher: Publisher name
        isbn: ISBN for books
        issn: ISSN for journals
        tags: List of tags
        collections: List of collection keys
        extra: Extra metadata fields
    """

    title: str = Field(default="", description="Paper title")
    authors: List[Author] = Field(default_factory=list, description="List of authors")
    year: Optional[int] = Field(default=None, description="Publication year")
    journal: Optional[str] = Field(default=None, description="Journal name")
    doi: Optional[str] = Field(default=None, description="Digital Object Identifier")
    url: Optional[str] = Field(default=None, description="URL to the paper")
    abstract: Optional[str] = Field(default=None, description="Paper abstract")
    publication_title: Optional[str] = Field(default=None, description="Publication title")
    volume: Optional[str] = Field(default=None, description="Journal volume")
    issue: Optional[str] = Field(default=None, description="Journal issue")
    pages: Optional[str] = Field(default=None, description="Page range")
    date: Optional[str] = Field(default=None, description="Full publication date")
    item_type: Optional[str] = Field(default=None, description="Type of item")
    publisher: Optional[str] = Field(default=None, description="Publisher name")
    isbn: Optional[str] = Field(default=None, description="ISBN for books")
    issn: Optional[str] = Field(default=None, description="ISSN for journals")
    tags: List[str] = Field(default_factory=list, description="List of tags")
    collections: List[str] = Field(default_factory=list, description="List of collection keys")
    extra: Optional[str] = Field(default=None, description="Extra metadata")


class Paper(BaseModel):
    """
    Represents a paper from Zotero.

    Attributes:
        key: Zotero item key (unique identifier)
        metadata: Paper metadata
        has_attachment: Whether the paper has a PDF attachment
        attachment_path: Local path to downloaded PDF (if available)
        version: Item version number
    """

    key: str = Field(..., description="Zotero item key")
    metadata: Metadata = Field(..., description="Paper metadata")
    has_attachment: bool = Field(default=False, description="Whether paper has attachment")
    attachment_path: Optional[Path] = Field(default=None, description="Path to PDF attachment")
    version: Optional[int] = Field(default=None, description="Item version number")
