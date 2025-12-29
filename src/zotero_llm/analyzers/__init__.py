"""Analysis orchestration module for zotero_llm.

This module provides the main orchestration logic for analyzing academic papers
using LLMs. It coordinates the workflow between Zotero, PDF processing, and LLM
providers.

Main Components:
    - PaperAnalyzer: Main orchestrator for the analysis workflow
    - AnalysisResult: Data model for analysis results
    - Storage utilities: Functions for saving results to Zotero and files

Example:
    from zotero_llm.config import get_settings
    from zotero_llm.zotero import ZoteroClient
    from zotero_llm.llm import LLMFactory
    from zotero_llm.analyzers import PaperAnalyzer, save_analysis_result

    settings = get_settings()
    client = ZoteroClient(settings)
    factory = LLMFactory()

    analyzer = PaperAnalyzer(
        settings=settings,
        zotero_client=client,
        llm_factory=factory
    )

    result = analyzer.analyze_paper(
        paper_key="ABC123",
        llm_provider="claude-code",
        analysis_type="comprehensive"
    )

    save_analysis_result(
        result=result,
        output_dir=settings.output_dir,
        save_to_zotero=True,
        zotero_client=client
    )
"""

from zotero_llm.analyzers.models import AnalysisResult
from zotero_llm.analyzers.paper_analyzer import PaperAnalyzer
from zotero_llm.analyzers.storage import (
    save_to_zotero_note,
    save_to_file,
    save_analysis_result,
)

__all__ = [
    "PaperAnalyzer",
    "AnalysisResult",
    "save_to_zotero_note",
    "save_to_file",
    "save_analysis_result",
]
