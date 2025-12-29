"""Zotero integration module."""

from zotero_llm.zotero.client import ZoteroClient
from zotero_llm.zotero.models import Author, Metadata, Paper

__all__ = ["ZoteroClient", "Author", "Metadata", "Paper"]
