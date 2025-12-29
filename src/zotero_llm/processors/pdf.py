"""PDF processing module for extracting text, images, and metadata from PDF documents."""

from pathlib import Path
from typing import List, Optional
import pymupdf

from zotero_llm.utils.exceptions import PDFProcessingError


class PDFProcessor:
    """Process PDF files to extract text, images, and metadata.

    This class provides methods to extract various content from PDF files,
    including text (with optional OCR), embedded images, page renderings,
    and document metadata.

    Attributes:
        pdf_path: Path to the PDF file.
        doc: PyMuPDF document object.

    Example:
        with PDFProcessor(Path("paper.pdf")) as processor:
            text = processor.extract_text(use_ocr=True)
            images = processor.extract_images()
            metadata = processor.get_metadata()
    """

    def __init__(self, pdf_path: Path):
        """Initialize PDF processor with a PDF file.

        Args:
            pdf_path: Path to the PDF file to process.

        Raises:
            PDFProcessingError: If PDF cannot be opened or is invalid.
        """
        self.pdf_path = Path(pdf_path)

        if not self.pdf_path.exists():
            raise PDFProcessingError(f"PDF file not found: {pdf_path}")

        try:
            self.doc = pymupdf.open(str(self.pdf_path))
        except Exception as e:
            raise PDFProcessingError(f"Failed to open PDF: {e}") from e

        # Check if PDF is encrypted
        if self.doc.is_encrypted:
            raise PDFProcessingError(f"PDF is encrypted: {pdf_path}")

    def extract_text(self, use_ocr: bool = False) -> str:
        """Extract all text from the PDF document.

        Args:
            use_ocr: If True, use OCR for pages that appear to be scanned.
                    If False, only extract embedded text.

        Returns:
            Extracted text from all pages concatenated together.

        Raises:
            PDFProcessingError: If text extraction fails.
        """
        try:
            text_parts = []

            for page_num, page in enumerate(self.doc):
                try:
                    # First try regular text extraction
                    text = page.get_text()

                    # If OCR is enabled and page appears to be scanned
                    if use_ocr and not text.strip():
                        try:
                            tp = page.get_textpage_ocr()
                            text = page.get_text(textpage=tp)
                        except Exception as ocr_error:
                            # OCR failed, continue with empty text
                            text = ""

                    text_parts.append(text)

                except Exception as page_error:
                    raise PDFProcessingError(
                        f"Failed to extract text from page {page_num + 1}: {page_error}"
                    ) from page_error

            return "\n\n".join(text_parts)

        except PDFProcessingError:
            raise
        except Exception as e:
            raise PDFProcessingError(f"Text extraction failed: {e}") from e

    def extract_images(
        self,
        min_width: int = 100,
        min_height: int = 100
    ) -> List[bytes]:
        """Extract embedded images from the PDF.

        Args:
            min_width: Minimum width in pixels to include an image.
            min_height: Minimum height in pixels to include an image.

        Returns:
            List of image data as bytes. Images are returned in their
            original format (JPEG, PNG, etc.).

        Raises:
            PDFProcessingError: If image extraction fails.
        """
        try:
            images = []
            seen_xrefs = set()  # Track extracted images to avoid duplicates

            for page_num, page in enumerate(self.doc):
                try:
                    image_list = page.get_images(full=True)

                    for img_info in image_list:
                        xref = img_info[0]
                        smask = img_info[1]  # Transparency mask

                        # Skip if already extracted
                        if xref in seen_xrefs:
                            continue

                        try:
                            # Extract the base image
                            image_dict = self.doc.extract_image(xref)

                            # Check image dimensions
                            width = image_dict.get("width", 0)
                            height = image_dict.get("height", 0)

                            if width < min_width or height < min_height:
                                continue

                            image_data = image_dict["image"]

                            # Handle transparency mask if present
                            if smask != 0:
                                try:
                                    pix_without_alpha = pymupdf.Pixmap(image_data)
                                    mask_dict = self.doc.extract_image(smask)
                                    mask = pymupdf.Pixmap(mask_dict["image"])
                                    pix = pymupdf.Pixmap(pix_without_alpha, mask)
                                    image_data = pix.tobytes()
                                except Exception:
                                    # If transparency handling fails, use original image
                                    pass

                            images.append(image_data)
                            seen_xrefs.add(xref)

                        except Exception as img_error:
                            # Skip problematic images
                            continue

                except Exception as page_error:
                    raise PDFProcessingError(
                        f"Failed to extract images from page {page_num + 1}: {page_error}"
                    ) from page_error

            return images

        except PDFProcessingError:
            raise
        except Exception as e:
            raise PDFProcessingError(f"Image extraction failed: {e}") from e

    def extract_page_as_image(
        self,
        page_num: int,
        dpi: int = 150
    ) -> bytes:
        """Render a specific page as an image.

        Args:
            page_num: Page number (0-indexed) to render.
            dpi: Resolution in dots per inch for the rendered image.

        Returns:
            PNG image data as bytes.

        Raises:
            PDFProcessingError: If page rendering fails or page number is invalid.
        """
        try:
            if page_num < 0 or page_num >= len(self.doc):
                raise PDFProcessingError(
                    f"Invalid page number {page_num}. "
                    f"Document has {len(self.doc)} pages."
                )

            page = self.doc[page_num]

            # Calculate zoom factor from DPI (72 DPI is the default)
            zoom = dpi / 72
            matrix = pymupdf.Matrix(zoom, zoom)

            # Render page as pixmap
            pix = page.get_pixmap(matrix=matrix)

            # Convert to PNG bytes
            image_bytes = pix.tobytes("png")

            return image_bytes

        except PDFProcessingError:
            raise
        except Exception as e:
            raise PDFProcessingError(
                f"Failed to render page {page_num} as image: {e}"
            ) from e

    def get_metadata(self) -> dict:
        """Extract PDF metadata.

        Returns:
            Dictionary containing metadata fields such as title, author,
            subject, keywords, creator, producer, creation date, etc.
            Also includes page count and PDF version.

        Raises:
            PDFProcessingError: If metadata extraction fails.
        """
        try:
            metadata = self.doc.metadata.copy() if self.doc.metadata else {}

            # Add additional useful information
            metadata['page_count'] = len(self.doc)
            metadata['pages'] = len(self.doc)  # Alias for consistency

            # Try to get PDF version (different PyMuPDF versions have different APIs)
            try:
                if hasattr(self.doc, 'pdf_version'):
                    metadata['pdf_version'] = self.doc.pdf_version
                elif hasattr(self.doc, 'pdfVersion'):
                    metadata['pdf_version'] = self.doc.pdfVersion
            except:
                pass  # PDF version is optional

            metadata['is_encrypted'] = self.doc.is_encrypted

            return metadata

        except Exception as e:
            raise PDFProcessingError(f"Failed to extract metadata: {e}") from e

    def close(self):
        """Close the PDF document and free resources."""
        if hasattr(self, 'doc') and self.doc:
            self.doc.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
        return False
