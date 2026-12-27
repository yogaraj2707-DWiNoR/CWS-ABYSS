"""
Validation Utilities

Provides reusable validation functions
for application inputs and uploaded file metadata.
"""

import re

from pathlib import Path
from typing import Any, Dict, Optional

from app.utils.file_utils import (
    IMAGE_EXTENSIONS,
    VIDEO_EXTENSIONS,
    DOCUMENT_EXTENSIONS,
)


EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)

GOOGLE_DRIVE_ID_PATTERN = re.compile(
    r"^[A-Za-z0-9_-]{10,}$"
)


def validate_email(email: str) -> bool:
    """Validate basic email address syntax."""

    if not email:
        return False

    return bool(EMAIL_PATTERN.fullmatch(email.strip()))


def validate_filename(filename: str) -> bool:
    """
    Validate a filename.

    Rejects empty names, path traversal,
    and filesystem path separators.
    """

    if not filename or not filename.strip():
        return False

    if filename in {".", ".."}:
        return False

    if "/" in filename or "\\" in filename:
        return False

    if "\x00" in filename:
        return False

    return True


def validate_file_extension(
    filename: str,
    allowed_extensions: Optional[set] = None,
) -> bool:
    """Check whether a filename has an allowed extension."""

    if not validate_filename(filename):
        return False

    extension = Path(filename).suffix.lower()

    if not extension:
        return False

    if allowed_extensions is None:
        allowed_extensions = (
            IMAGE_EXTENSIONS
            | VIDEO_EXTENSIONS
            | DOCUMENT_EXTENSIONS
        )

    return extension in allowed_extensions


def validate_media_file(filename: str) -> bool:
    """Check whether a file is a supported image or video."""

    allowed = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS

    return validate_file_extension(
        filename,
        allowed,
    )


def validate_document_file(filename: str) -> bool:
    """Check whether a file is a supported document."""

    return validate_file_extension(
        filename,
        DOCUMENT_EXTENSIONS,
    )


def validate_google_drive_id(drive_file_id: str) -> bool:
    """Perform basic syntax validation on a Drive file ID."""

    if not drive_file_id:
        return False

    return bool(
        GOOGLE_DRIVE_ID_PATTERN.fullmatch(
            drive_file_id.strip()
        )
    )


def validate_file_size(
    size_bytes: int,
    maximum_size_mb: int = 500,
) -> bool:
    """Check whether a file is within the permitted size."""

    if size_bytes < 0 or maximum_size_mb <= 0:
        return False

    maximum_size_bytes = maximum_size_mb * 1024 * 1024

    return size_bytes <= maximum_size_bytes


def validate_metadata(
    metadata: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Validate basic media/document metadata.

    Returns validation status and error messages.
    """

    errors = []

    if not isinstance(metadata, dict):
        return {
            "valid": False,
            "errors": ["Metadata must be a dictionary."],
        }

    filename = metadata.get("filename")

    if filename and not validate_filename(str(filename)):
        errors.append("Invalid filename.")

    drive_file_id = metadata.get("google_drive_file_id")

    if drive_file_id and not validate_google_drive_id(
        str(drive_file_id)
    ):
        errors.append("Invalid Google Drive file ID.")

    file_size = metadata.get("size_bytes")

    if file_size is not None:

        if not isinstance(file_size, int) or file_size < 0:
            errors.append("Invalid file size.")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
    }