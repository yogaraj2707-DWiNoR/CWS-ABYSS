"""
Indexing Tasks

Handles indexing of processed media and documents
into the application database.

Google Drive file IDs are used to identify original files
and prevent duplicate indexing.
"""

import logging
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from app.repositories.media_repository import MediaRepository
from app.repositories.document_repository import DocumentRepository


logger = logging.getLogger(__name__)


def index_media_record(
    db: Session,
    media_data: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Index a processed media record.

    If the Google Drive file ID already exists,
    update the existing database record.

    Otherwise, create a new record.
    """

    drive_file_id = media_data.get("google_drive_file_id")

    if not drive_file_id:
        raise ValueError(
            "Media record must contain google_drive_file_id."
        )

    repository = MediaRepository(db)

    try:

        existing_media = repository.get_by_drive_id(
            drive_file_id
        )

        if existing_media:

            updated_media = repository.update(
                existing_media.id,
                media_data,
            )

            logger.info(
                "Updated indexed media: %s",
                drive_file_id,
            )

            return {
                "status": "updated",
                "record_id": updated_media.id,
                "google_drive_file_id": drive_file_id,
            }

        media = repository.create(media_data)

        logger.info(
            "Indexed new media: %s",
            drive_file_id,
        )

        return {
            "status": "created",
            "record_id": media.id,
            "google_drive_file_id": drive_file_id,
        }

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to index media: %s",
            drive_file_id,
        )
        raise


def index_document_record(
    db: Session,
    document_data: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Index a processed document.

    Existing records are updated using their Google Drive ID.
    New documents are inserted into the database.

    AI-extracted information must not automatically
    be marked as institutionally verified.
    """

    drive_file_id = document_data.get("google_drive_file_id")

    if not drive_file_id:
        raise ValueError(
            "Document record must contain google_drive_file_id."
        )

    repository = DocumentRepository(db)

    try:

        existing_document = repository.get_by_drive_id(
            drive_file_id
        )

        if existing_document:

            updated_document = repository.update(
                existing_document.id,
                document_data,
            )

            logger.info(
                "Updated indexed document: %s",
                drive_file_id,
            )

            return {
                "status": "updated",
                "record_id": updated_document.id,
                "google_drive_file_id": drive_file_id,
            }

        # Do not automatically approve newly indexed documents.
        safe_document_data = dict(document_data)
        safe_document_data.setdefault("is_verified", False)

        document = repository.create(safe_document_data)

        logger.info(
            "Indexed new document: %s",
            drive_file_id,
        )

        return {
            "status": "created",
            "record_id": document.id,
            "google_drive_file_id": drive_file_id,
        }

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to index document: %s",
            drive_file_id,
        )
        raise


def index_multiple_media(
    db: Session,
    media_records: list,
) -> Dict[str, Any]:
    """Index multiple media records."""

    results = {
        "total": len(media_records),
        "created": 0,
        "updated": 0,
        "failed": 0,
        "errors": [],
    }

    for media_data in media_records:

        try:

            result = index_media_record(
                db,
                media_data,
            )

            results[result["status"]] += 1

        except Exception as exc:

            results["failed"] += 1

            results["errors"].append({
                "google_drive_file_id": media_data.get(
                    "google_drive_file_id"
                ),
                "error": str(exc),
            })

    return results


def index_multiple_documents(
    db: Session,
    document_records: list,
) -> Dict[str, Any]:
    """Index multiple document records."""

    results = {
        "total": len(document_records),
        "created": 0,
        "updated": 0,
        "failed": 0,
        "errors": [],
    }

    for document_data in document_records:

        try:

            result = index_document_record(
                db,
                document_data,
            )

            results[result["status"]] += 1

        except Exception as exc:

            results["failed"] += 1

            results["errors"].append({
                "google_drive_file_id": document_data.get(
                    "google_drive_file_id"
                ),
                "error": str(exc),
            })

    return results