"""Image extraction and processing utilities for PDF documents."""

from pathlib import Path
from typing import List, Tuple
import hashlib


def filter_images(
    images: List[bytes],
    min_size: Tuple[int, int]
) -> List[bytes]:
    """Filter out small or noise images based on size.

    This function filters images by checking their dimensions against
    minimum size requirements. It's useful for removing small icons,
    bullets, or other decorative elements that aren't meaningful content.

    Args:
        images: List of image data as bytes.
        min_size: Tuple of (min_width, min_height) in pixels.

    Returns:
        List of filtered image data that meet the minimum size criteria.

    Note:
        This function currently filters based on simple heuristics.
        Images are kept if they appear to meet basic size requirements
        based on byte size as a proxy (actual size detection would
        require decoding each image).
    """
    if not images:
        return []

    min_width, min_height = min_size
    filtered = []

    # Use byte size as a rough proxy for image size
    # This is a heuristic: larger byte size generally means larger image
    # A more accurate approach would decode each image, but that's slower
    min_bytes = min_width * min_height // 10  # Rough estimate

    for image_data in images:
        if len(image_data) >= min_bytes:
            filtered.append(image_data)

    return filtered


def save_images(
    images: List[bytes],
    output_dir: Path
) -> List[Path]:
    """Save extracted images to files.

    Images are saved with sequential filenames based on content hash
    to avoid duplicates. The function attempts to determine the image
    format from the data and uses appropriate file extensions.

    Args:
        images: List of image data as bytes.
        output_dir: Directory where images should be saved.

    Returns:
        List of Path objects pointing to the saved image files.

    Raises:
        OSError: If directory creation or file writing fails.
    """
    if not images:
        return []

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    saved_paths = []
    seen_hashes = set()  # Track duplicates

    for idx, image_data in enumerate(images):
        # Calculate hash to detect duplicates
        image_hash = hashlib.sha256(image_data).hexdigest()[:16]

        # Skip if we've already saved this exact image
        if image_hash in seen_hashes:
            continue

        seen_hashes.add(image_hash)

        # Detect image format from magic bytes
        ext = _detect_image_format(image_data)

        # Create filename
        filename = f"image_{idx:03d}_{image_hash}.{ext}"
        file_path = output_dir / filename

        # Write image data
        with open(file_path, 'wb') as f:
            f.write(image_data)

        saved_paths.append(file_path)

    return saved_paths


def _detect_image_format(image_data: bytes) -> str:
    """Detect image format from magic bytes.

    Args:
        image_data: Raw image data as bytes.

    Returns:
        File extension string ('png', 'jpg', 'gif', etc.).
    """
    if not image_data:
        return 'bin'

    # Check magic bytes for common image formats
    if image_data.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png'
    elif image_data.startswith(b'\xff\xd8\xff'):
        return 'jpg'
    elif image_data.startswith(b'GIF87a') or image_data.startswith(b'GIF89a'):
        return 'gif'
    elif image_data.startswith(b'BM'):
        return 'bmp'
    elif image_data.startswith(b'RIFF') and b'WEBP' in image_data[:12]:
        return 'webp'
    elif image_data.startswith(b'\x00\x00\x01\x00') or image_data.startswith(b'\x00\x00\x02\x00'):
        return 'ico'
    elif image_data.startswith(b'II*\x00') or image_data.startswith(b'MM\x00*'):
        return 'tiff'
    else:
        # Default to png for unknown formats
        return 'png'
