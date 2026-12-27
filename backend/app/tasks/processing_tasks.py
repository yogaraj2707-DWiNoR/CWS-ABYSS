"""
Processing Tasks

Coordinates background processing of media and documents.

Uses the existing processors:
- MediaProcessor
- DocumentProcessor

These tasks do not modify original Google Drive files.
"""

import logging
import os

from typing import Any, Dict, List, Optional

from app.processors.media_processor import MediaProcessor
from app.processors.document_processor import DocumentProcessor


logger = logging.getLogger(__name__)


def process_media_file(
    file_path: str,
    thumbnail_directory: str,
    google_drive_file_id: str,
    original_filename: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Process an image or video file.

    Extracts technical metadata and generates a thumbnail.

    Args:
        file_path: Local path to the downloaded file.
        thumbnail_directory: Directory for generated thumbnails.
        google_drive_file_id: Original Google Drive file ID.
        original_filename: Original filename in Drive.

    Returns:
        Processed media information.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(
            f"Media file not found: {file_path}"
        )

    os.makedirs(
        thumbnail_directory,
        exist_ok=True,
    )

    logger.info(
        "Starting media processing: %s",
        google_drive_file_id,
    )

    try:

        processor = MediaProcessor()

        processed_data = processor.process(
            file_path=file_path,
            thumbnail_directory=thumbnail_directory,
        )

        if not isinstance(processed_data, dict):
            raise TypeError(
                "MediaProcessor must return a dictionary."
            )

        media_record = {
            **processed_data,
            "google_drive_file_id": google_drive_file_id,
            "filename": original_filename or os.path.basename(file_path),
        }

        logger.info(
            "Media processing completed: %s",
            google_drive_file_id,
        )

        return {
            "status": "completed",
            "google_drive_file_id": google_drive_file_id,
            "media_data": media_record,
        }

    except Exception:

        logger.exception(
            "Media processing failed: %s",
            google_drive_file_id,
        )

        raise


def process_document_file(
    file_path: str,
    google_drive_file_id: str,
    original_filename: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Process a document and extract its text.

    Supports formats implemented by DocumentProcessor.

    Args:
        file_path: Local path to the downloaded document.
        google_drive_file_id: Original Google Drive file ID.
        original_filename: Original filename in Drive.

    Returns:
        Processed document information.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(
            f"Document file not found: {file_path}"
        )

    logger.info(
        "Starting document processing: %s",
        google_drive_file_id,
    )

    try:

        processor = DocumentProcessor()

        processed_data = processor.process(file_path)

        if not isinstance(processed_data, dict):
            raise TypeError(
                "DocumentProcessor must return a dictionary."
            )

        document_record = {
            **processed_data,
            "google_drive_file_id": google_drive_file_id,
            "title": original_filename or os.path.basename(file_path),
            "is_verified": False,
        }

        logger.info(
            "Document processing completed: %s",
            google_drive_file_id,
        )

        return {
            "status": "completed",
            "google_drive_file_id": google_drive_file_id,
            "document_data": document_record,
        }

    except Exception:

        logger.exception(
            "Document processing failed: %s",
            google_drive_file_id,
        )

        raise


def process_multiple_media(
    media_files: List[Dict[str, Any]],
    thumbnail_directory: str,
) -> Dict[str, Any]:
    """
    Process multiple media files.

    Each media item should contain:
    - file_path
    - google_drive_file_id
    - original_filename (optional)
    """

    results = {
        "total": len(media_files),
        "processed": 0,
        "failed": 0,
        "records": [],
        "errors": [],
    }

    for media in media_files:

        try:

            result = process_media_file(
                file_path=media["file_path"],
                thumbnail_directory=thumbnail_directory,
                google_drive_file_id=media["google_drive_file_id"],
                original_filename=media.get("original_filename"),
            )

            results["processed"] += 1
            results["records"].append(result["media_data"])

        except Exception as exc:

            results["failed"] += 1

            results["errors"].append({
                "google_drive_file_id": media.get(
                    "google_drive_file_id"
                ),
                "error": str(exc),
            })

    return results


def process_multiple_documents(
    document_files: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Process multiple documents.

    Each document item should contain:
    - file_path
    - google_drive_file_id
    - original_filename (optional)
    """

    results = {
        "total": len(document_files),
        "processed": 0,
        "failed": 0,
        "records": [],
        "errors": [],
    }

    for document in document_files:

        try:

            result = process_document_file(
                file_path=document["file_path"],
                google_drive_file_id=document["google_drive_file_id"],
                original_filename=document.get("original_filename"),
            )

            results["processed"] += 1
            results["records"].append(result["document_data"])

        except Exception as exc:

            results["failed"] += 1

            results["errors"].append({
                "google_drive_file_id": document.get(
                    "google_drive_file_id"
                ),
                "error": str(exc),
            })

    return results