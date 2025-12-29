"""Main paper analyzer that orchestrates the analysis workflow."""

import logging
from pathlib import Path
from typing import List, Optional

from zotero_llm.config import Settings
from zotero_llm.zotero.client import ZoteroClient
from zotero_llm.llm.factory import LLMFactory
from zotero_llm.llm.base import BaseLLMProvider, LLMResponse
from zotero_llm.llm.prompts import get_analysis_prompt, get_multimodal_prompt
from zotero_llm.processors import PDFProcessor, clean_text
from zotero_llm.utils.exceptions import (
    ZoteroLLMError,
    ZoteroAPIError,
    PDFProcessingError,
    LLMProviderError,
)
from zotero_llm.analyzers.models import AnalysisResult


logger = logging.getLogger(__name__)


class PaperAnalyzer:
    """
    Main orchestrator for analyzing academic papers.

    This class coordinates the entire analysis workflow:
    1. Fetch paper from Zotero
    2. Download PDF attachment if available
    3. Extract text and images from PDF
    4. Clean and process text
    5. Send to LLM provider for analysis
    6. Return structured results

    The analyzer supports different analysis modes:
    - text-only: Analyze only the text content
    - images-only: Analyze only the images/figures
    - multimodal: Analyze both text and images together
    - comprehensive: Full analysis with all available content

    It handles edge cases gracefully, such as papers without PDFs
    (analyzing only abstract/metadata).
    """

    def __init__(
        self,
        settings: Settings,
        zotero_client: ZoteroClient,
        llm_factory: LLMFactory,
        output_dir: Optional[Path] = None
    ) -> None:
        """
        Initialize the paper analyzer.

        Args:
            settings: Application settings
            zotero_client: Initialized Zotero client
            llm_factory: Factory for creating LLM providers
            output_dir: Directory for temporary files and downloads
                       (defaults to settings.output_dir)
        """
        self.settings = settings
        self.zotero_client = zotero_client
        self.llm_factory = llm_factory
        self.output_dir = output_dir or settings.output_dir

        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"Initialized PaperAnalyzer with output directory: {self.output_dir}")

    def analyze_paper(
        self,
        paper_key: str,
        llm_provider: str,
        analysis_type: str = "comprehensive",
        use_ocr: bool = False,
        custom_prompt: Optional[str] = None
    ) -> AnalysisResult:
        """
        Analyze a paper from Zotero.

        Args:
            paper_key: Zotero item key of the paper to analyze
            llm_provider: Name of the LLM provider to use
                         (e.g., "claude-code", "gemini-api", "gemini-cli")
            analysis_type: Type of analysis to perform
                          ("comprehensive", "summary", "methodology", "text-only",
                           "images-only", "multimodal")
            use_ocr: Whether to use OCR for scanned pages (default: False)
            custom_prompt: Optional custom prompt to override default prompts

        Returns:
            AnalysisResult containing the analysis and metadata

        Raises:
            ZoteroAPIError: If fetching the paper fails
            LLMProviderError: If the LLM analysis fails
            ZoteroLLMError: For other analysis failures
        """
        logger.info(
            f"Starting analysis of paper {paper_key} using {llm_provider} "
            f"(type: {analysis_type}, OCR: {use_ocr})"
        )

        try:
            # Step 1: Fetch paper from Zotero
            paper = self._fetch_paper(paper_key)

            # Step 2: Create LLM provider
            llm = self._create_llm_provider(llm_provider)

            # Step 3: Extract content from PDF (if available)
            text_content, images, pdf_path = self._extract_content(
                paper_key=paper_key,
                has_attachment=paper.has_attachment,
                use_ocr=use_ocr,
                analysis_type=analysis_type
            )

            # Step 4: Fallback to abstract/metadata if no PDF content
            if not text_content and not images:
                logger.warning(
                    f"No PDF content available for paper {paper_key}, "
                    "using abstract and metadata"
                )
                text_content = self._prepare_metadata_only_content(paper)

            # Step 5: Prepare prompt
            prompt = self._prepare_prompt(analysis_type, custom_prompt)

            # Step 6: Perform analysis
            llm_response = self._perform_analysis(
                llm=llm,
                text_content=text_content,
                images=images,
                prompt=prompt,
                analysis_type=analysis_type
            )

            # Step 7: Create and return analysis result
            result = AnalysisResult(
                paper=paper,
                analysis=llm_response.content,
                analysis_type=analysis_type,
                llm_provider=llm_provider,
                model=llm_response.model,
                pdf_path=pdf_path,
                has_images=bool(images),
                has_text=bool(text_content),
                token_usage=llm_response.usage,
                metadata=llm_response.metadata or {}
            )

            logger.info(
                f"Successfully completed analysis of paper {paper_key} "
                f"(tokens: {llm_response.usage})"
            )

            return result

        except (ZoteroAPIError, LLMProviderError, PDFProcessingError):
            # Re-raise expected exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected error analyzing paper {paper_key}: {e}")
            raise ZoteroLLMError(f"Failed to analyze paper {paper_key}: {e}") from e

    def _fetch_paper(self, paper_key: str):
        """
        Fetch paper from Zotero.

        Args:
            paper_key: Zotero item key

        Returns:
            Paper object

        Raises:
            ZoteroAPIError: If fetching fails
        """
        logger.info(f"Fetching paper {paper_key} from Zotero")
        try:
            paper = self.zotero_client.get_paper_by_id(paper_key)
            logger.info(f"Fetched paper: {paper.metadata.title}")
            return paper
        except ZoteroAPIError as e:
            logger.error(f"Failed to fetch paper {paper_key}: {e}")
            raise

    def _create_llm_provider(self, llm_provider: str) -> BaseLLMProvider:
        """
        Create LLM provider instance.

        Args:
            llm_provider: Name of the provider

        Returns:
            Configured LLM provider

        Raises:
            LLMProviderError: If provider creation fails
        """
        logger.info(f"Creating LLM provider: {llm_provider}")
        try:
            return self.llm_factory.create(llm_provider, self.settings)
        except Exception as e:
            logger.error(f"Failed to create LLM provider {llm_provider}: {e}")
            raise LLMProviderError(
                f"Failed to create LLM provider {llm_provider}: {e}"
            ) from e

    def _extract_content(
        self,
        paper_key: str,
        has_attachment: bool,
        use_ocr: bool,
        analysis_type: str
    ) -> tuple[Optional[str], List[bytes], Optional[Path]]:
        """
        Extract text and images from PDF.

        Args:
            paper_key: Zotero item key
            has_attachment: Whether the paper has a PDF attachment
            use_ocr: Whether to use OCR
            analysis_type: Type of analysis (determines what to extract)

        Returns:
            Tuple of (text_content, images, pdf_path)
        """
        text_content = None
        images = []
        pdf_path = None

        if not has_attachment:
            logger.info(f"Paper {paper_key} has no PDF attachment")
            return text_content, images, pdf_path

        try:
            # Download PDF
            pdf_path = self._download_pdf(paper_key)

            if not pdf_path:
                logger.warning(f"Failed to download PDF for paper {paper_key}")
                return text_content, images, pdf_path

            # Determine what to extract based on analysis type
            extract_text = analysis_type not in ["images-only"]
            extract_images = analysis_type not in ["text-only"]

            # Extract content using PDFProcessor
            with PDFProcessor(pdf_path) as processor:
                if extract_text:
                    logger.info("Extracting text from PDF")
                    raw_text = processor.extract_text(use_ocr=use_ocr)
                    text_content = clean_text(raw_text)
                    logger.info(f"Extracted {len(text_content)} characters of text")

                if extract_images:
                    logger.info("Extracting images from PDF")
                    images = processor.extract_images(min_width=100, min_height=100)
                    logger.info(f"Extracted {len(images)} images")

        except PDFProcessingError as e:
            logger.error(f"PDF processing error for paper {paper_key}: {e}")
            # Don't raise - we'll fall back to metadata-only analysis
            logger.warning("Continuing with metadata-only analysis")
        except Exception as e:
            logger.error(f"Unexpected error extracting content: {e}")
            # Don't raise - we'll fall back to metadata-only analysis
            logger.warning("Continuing with metadata-only analysis")

        return text_content, images, pdf_path

    def _download_pdf(self, paper_key: str) -> Optional[Path]:
        """
        Download PDF attachment from Zotero.

        Args:
            paper_key: Zotero item key

        Returns:
            Path to downloaded PDF, or None if download failed
        """
        try:
            logger.info(f"Downloading PDF for paper {paper_key}")
            download_dir = self.output_dir / "pdfs"
            pdf_path = self.zotero_client.get_attachment(paper_key, download_dir)

            if pdf_path:
                logger.info(f"Downloaded PDF to {pdf_path}")
            else:
                logger.warning(f"No PDF attachment found for paper {paper_key}")

            return pdf_path

        except ZoteroAPIError as e:
            logger.error(f"Failed to download PDF for {paper_key}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error downloading PDF: {e}")
            return None

    def _prepare_metadata_only_content(self, paper) -> str:
        """
        Prepare content for analysis when no PDF is available.

        Args:
            paper: Paper object

        Returns:
            Formatted text containing metadata and abstract
        """
        logger.info("Preparing metadata-only content for analysis")

        content_parts = []

        content_parts.append(f"Title: {paper.metadata.title}")

        if paper.metadata.authors:
            authors = ", ".join([author.name for author in paper.metadata.authors])
            content_parts.append(f"Authors: {authors}")

        if paper.metadata.year:
            content_parts.append(f"Year: {paper.metadata.year}")

        if paper.metadata.journal:
            content_parts.append(f"Journal: {paper.metadata.journal}")

        if paper.metadata.abstract:
            content_parts.append(f"\nAbstract:\n{paper.metadata.abstract}")

        if paper.metadata.tags:
            tags = ", ".join(paper.metadata.tags)
            content_parts.append(f"\nTags: {tags}")

        content = "\n".join(content_parts)

        content += "\n\n[Note: Full PDF text is not available. Analysis is based on metadata and abstract only.]"

        return content

    def _prepare_prompt(
        self,
        analysis_type: str,
        custom_prompt: Optional[str]
    ) -> str:
        """
        Prepare the analysis prompt.

        Args:
            analysis_type: Type of analysis
            custom_prompt: Optional custom prompt

        Returns:
            Formatted prompt string
        """
        if custom_prompt:
            logger.info("Using custom prompt")
            return custom_prompt

        # Map analysis types to prompt types
        prompt_type_map = {
            "comprehensive": "comprehensive",
            "summary": "summary",
            "methodology": "methodology",
            "concepts": "concepts",
            "text-only": "comprehensive",
            "images-only": "figures",
            "multimodal": "comprehensive",
        }

        prompt_type = prompt_type_map.get(analysis_type, "comprehensive")

        if analysis_type == "multimodal":
            prompt = get_multimodal_prompt(task=prompt_type)
        else:
            prompt = get_analysis_prompt(task=prompt_type)

        logger.info(f"Using {prompt_type} prompt for {analysis_type} analysis")
        return prompt

    def _perform_analysis(
        self,
        llm: BaseLLMProvider,
        text_content: Optional[str],
        images: List[bytes],
        prompt: str,
        analysis_type: str
    ) -> LLMResponse:
        """
        Perform the LLM analysis.

        Args:
            llm: LLM provider instance
            text_content: Text content to analyze
            images: Images to analyze
            prompt: Analysis prompt
            analysis_type: Type of analysis

        Returns:
            LLM response

        Raises:
            LLMProviderError: If analysis fails
        """
        try:
            logger.info(f"Performing {analysis_type} analysis")

            # Choose analysis method based on content and type
            if analysis_type == "images-only" and images:
                logger.info(f"Analyzing {len(images)} images only")
                response = llm.analyze_images(images=images, prompt=prompt)

            elif analysis_type == "text-only" or not images:
                if not text_content:
                    raise LLMProviderError("No text content available for text-only analysis")
                logger.info("Analyzing text only")
                response = llm.analyze_text(text=text_content, prompt=prompt)

            elif text_content and images and analysis_type in ["multimodal", "comprehensive"]:
                logger.info(f"Analyzing text and {len(images)} images together")
                response = llm.analyze_multimodal(
                    text=text_content,
                    images=images,
                    prompt=prompt
                )

            elif text_content:
                logger.info("Analyzing text only (no images available)")
                response = llm.analyze_text(text=text_content, prompt=prompt)

            else:
                raise LLMProviderError(
                    "No content available for analysis (neither text nor images)"
                )

            logger.info("Analysis completed successfully")
            return response

        except LLMProviderError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error during LLM analysis: {e}")
            raise LLMProviderError(f"LLM analysis failed: {e}") from e

    def analyze_batch(
        self,
        paper_keys: List[str],
        llm_provider: str,
        analysis_type: str = "comprehensive",
        use_ocr: bool = False,
        custom_prompt: Optional[str] = None,
        continue_on_error: bool = True
    ) -> List[AnalysisResult]:
        """
        Analyze multiple papers in batch.

        Args:
            paper_keys: List of Zotero item keys to analyze
            llm_provider: Name of the LLM provider to use
            analysis_type: Type of analysis to perform
            use_ocr: Whether to use OCR for scanned pages
            custom_prompt: Optional custom prompt
            continue_on_error: If True, continue analyzing other papers when one fails

        Returns:
            List of AnalysisResult objects (may include results with errors)

        Note:
            If continue_on_error is True, failed analyses will have an error
            message in the result. If False, the method will raise an exception
            on the first failure.
        """
        logger.info(f"Starting batch analysis of {len(paper_keys)} papers")

        results = []

        for i, paper_key in enumerate(paper_keys, 1):
            logger.info(f"Analyzing paper {i}/{len(paper_keys)}: {paper_key}")

            try:
                result = self.analyze_paper(
                    paper_key=paper_key,
                    llm_provider=llm_provider,
                    analysis_type=analysis_type,
                    use_ocr=use_ocr,
                    custom_prompt=custom_prompt
                )
                results.append(result)
                logger.info(f"Successfully analyzed paper {i}/{len(paper_keys)}")

            except Exception as e:
                logger.error(f"Failed to analyze paper {paper_key}: {e}")

                if not continue_on_error:
                    raise

                # Create an error result
                try:
                    paper = self.zotero_client.get_paper_by_id(paper_key)
                    error_result = AnalysisResult(
                        paper=paper,
                        analysis="",
                        analysis_type=analysis_type,
                        llm_provider=llm_provider,
                        model="N/A",
                        error=str(e)
                    )
                    results.append(error_result)
                except Exception as fetch_error:
                    logger.error(
                        f"Could not create error result for {paper_key}: {fetch_error}"
                    )
                    continue

        logger.info(
            f"Batch analysis completed: {len(results)} results "
            f"({sum(1 for r in results if r.is_successful)} successful)"
        )

        return results
