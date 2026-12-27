"""
File Utilities

Provides reusable file-related helper functions
for the CWS Media & Information Hub.
"""

import os
import mimetypes
import hashlib

from pathlib import Path
from typing import Optional, Dict, Any


IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif",
    ".webp", ".bmp", ".tiff", ".tif"
}

VIDEO_EXTENSIONS = {
    ".mp4", ".mov", ".avi", ".mkv",
    ".webm", ".m4v", ".mpeg", ".mpg"
}

DOCUMENT_EXTENSIONS = {
    ".pdf", ".doc", ".docx",
    ".txt", ".ppt", ".pptx",
    ".xls", ".xlsx", ".csv"
}


def get_file_extension(filename: str) -> str:
    """Return a lowercase file extension."""

    return Path(filename).suffix.lower()


def get_file_category(filename: str) -> str:
    """Identify the general category of a file."""

    extension = get_file_extension(filename)

    if extension in IMAGE_EXTENSIONS:
        return "image"

    if extension in VIDEO_EXTENSIONS:
        return "video"

    if extension in DOCUMENT_EXTENSIONS:
        return "document"

    return "unknown"


def get_mime_type(filename: str) -> Optional[str]:
    """Identify the MIME type of a file."""

    mime_type, _ = mimetypes.guess_type(filename)

    return mime_type


def get_file_size(file_path: str) -> int:
    """Return file size in bytes."""

    if not os.path.isfile(file_path):
        raise FileNotFoundError(file_path)

    return os.path.getsize(file_path)


def format_file_size(size_bytes: int) -> str:
    """Convert bytes into a human-readable file size."""

    if size_bytes < 0:
        raise ValueError("File size cannot be negative.")

    if size_bytes == 0:
        return "0 B"

    units = ["B", "KB", "MB", "GB", "TB"]

    size = float(size_bytes)
    unit_index = 0

    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1

    return f"{size:.2f} {units[unit_index]}"


def calculate_file_hash(
    file_path: str,
    algorithm: str = "sha256",
) -> str:
    """
    Calculate a file hash.

    Useful for detecting whether downloaded content
    has changed between indexing operations.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(file_path)

    hasher = hashlib.new(algorithm)

    with open(file_path, "rb") as file:

        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            hasher.update(chunk)

    return hasher.hexdigest()


def get_file_information(file_path: str) -> Dict[str, Any]:
    """Return basic information about a file."""

    if not os.path.isfile(file_path):
        raise FileNotFoundError(file_path)

    filename = os.path.basename(file_path)
    size = get_file_size(file_path)

    return {
        "filename": filename,
        "extension": get_file_extension(filename),
        "category": get_file_category(filename),
        "mime_type": get_mime_type(filename),
        "size_bytes": size,
        "size_readable": format_file_size(size),
    }


def is_supported_file(filename: str) -> bool:
    """Check whether the file extension is supported."""

    return get_file_category(filename) != "unknown"