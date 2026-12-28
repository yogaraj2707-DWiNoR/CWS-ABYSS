"""
CWS Media & Information Hub
File: sync_service.py

Coordinates Google Drive scanning and metadata-only indexing.
Original Drive files are never moved, copied, or deleted.
"""

import logging
from datetime import datetime, timezone
from typing import Optional

from app.core.config import settings
from app.integrations.google_drive.file_scanner import GoogleDriveScanner
from app.repositories.media_repository import MediaRepository
from app.repositories.document_repository import DocumentRepository

logger = logging.getLogger(__name__)

_sync_status = {
    "status": "NOT_STARTED",
    "started_at": None,
    "completed_at": None,
    "total_files": 0,
    "total_media": 0,
    "total_documents": 0,
    "indexed_media": 0,
    "indexed_documents": 0,
    "error": None,
}


class GoogleDriveSyncError(Exception):
    """Raised when synchronisation fails."""


def _parse_drive_datetime(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


class SyncService:
    """Scans the configured Drive folder and refreshes the search index."""

    def __init__(self, db=None):
        self.db = db
        self.scanner = None

    def _index_scan_results(self, result):
        if self.db is None:
            raise GoogleDriveSyncError("Database session is required to refresh the index.")

        media_repository = MediaRepository(self.db)
        document_repository = DocumentRepository(self.db)
        indexed_media = 0
        indexed_documents = 0

        for item in result.get("media", []):
            file_id = item.get("id")
            name = item.get("name")
            mime_type = item.get("mimeType", "")
            if not file_id or not name:
                continue

            data = {
                "google_drive_file_id": file_id,
                "filename": name,
                "title": item.get("description") or name,
                "description": item.get("description"),
                "media_type": "image" if mime_type.startswith("image/") else "video",
                "mime_type": mime_type,
                "file_extension": name.rsplit(".", 1)[-1].lower() if "." in name else None,
                "file_size": int(item["size"]) if str(item.get("size", "")).isdigit() else None,
                "google_drive_url": item.get("webViewLink"),
                "drive_modified_at": _parse_drive_datetime(item.get("modifiedTime")),
                # Drive sharing permission is not the same as copyright/usage permission.
                # Never infer usage rights from a Drive role.
                "usage_rights": "not_recorded",
                "rights_notes": "Usage rights were not supplied by Drive metadata. Confirm CWS usage approval before reuse.",
                "metadata_source": "google_drive",
                "verification_status": "pending",
                "is_active": True,
            }
            existing = media_repository.get_by_drive_id(file_id)
            if existing:
                # Refresh source-controlled fields only; preserve human-curated wildlife metadata.
                update = {
                    key: value for key, value in data.items()
                    if key in {"filename", "mime_type", "file_extension", "file_size",
                               "google_drive_url", "drive_modified_at", "is_active"}
                }
                media_repository.update(existing.id, update)
            else:
                media_repository.create(data)
            indexed_media += 1

        for item in result.get("documents", []):
            file_id = item.get("id")
            name = item.get("name")
            if not file_id or not name:
                continue

            mime_type = item.get("mimeType")
            data = {
                "google_drive_file_id": file_id,
                "title": item.get("description") or name,
                "description": item.get("description"),
                "filename": name,
                "file_type": name.rsplit(".", 1)[-1].lower() if "." in name else None,
                "mime_type": mime_type,
                "file_size": int(item["size"]) if str(item.get("size", "")).isdigit() else None,
                "extracted_text": "",
                "tags": [],
                "google_drive_url": item.get("webViewLink"),
                "drive_modified_at": _parse_drive_datetime(item.get("modifiedTime")),
                "is_verified": False,
                "verification_status": "pending",
                "extraction_status": "pending",
                "is_active": True,
            }
            existing = document_repository.get_by_drive_id(file_id)
            if existing:
                update = {
                    key: value for key, value in data.items()
                    if key in {"title", "description", "filename", "file_type", "mime_type",
                               "file_size", "google_drive_url", "drive_modified_at", "is_active"}
                }
                document_repository.update(existing.id, update)
            else:
                document_repository.create(data)
            indexed_documents += 1

        return {
            "indexed_media": indexed_media,
            "indexed_documents": indexed_documents,
        }

    def start_sync(self, initiated_by: Optional[str] = None) -> dict:
        global _sync_status
        root_folder_id = settings.GOOGLE_DRIVE_ROOT_FOLDER_ID
        if not root_folder_id:
            raise GoogleDriveSyncError("Google Drive root folder ID is not configured.")
        if _sync_status["status"] == "RUNNING":
            return {
                "success": False,
                "message": "A synchronisation is already running.",
                "status": _sync_status,
            }

        started_at = datetime.now(timezone.utc).isoformat()
        _sync_status = {
            "status": "RUNNING",
            "started_at": started_at,
            "completed_at": None,
            "total_files": 0,
            "total_media": 0,
            "total_documents": 0,
            "indexed_media": 0,
            "indexed_documents": 0,
            "error": None,
        }
        logger.info("Google Drive index refresh started by %s", initiated_by or "system")

        try:
            self.scanner = GoogleDriveScanner()
            result = self.scanner.scan_and_categorise(folder_id=root_folder_id)
            counts = self._index_scan_results(result)
            completed_at = datetime.now(timezone.utc).isoformat()
            _sync_status = {
                "status": "COMPLETED",
                "started_at": started_at,
                "completed_at": completed_at,
                "total_files": result["total_files"],
                "total_media": result["total_media"],
                "total_documents": result["total_documents"],
                **counts,
                "error": None,
            }
            logger.info(
                "Drive index refresh completed: %s media, %s documents",
                counts["indexed_media"], counts["indexed_documents"],
            )
            return {
                "success": True,
                "message": "Drive scan completed and the search index was refreshed. Original files were not moved.",
                "status": _sync_status,
                "scan_result": {
                    "total_files": result["total_files"],
                    "total_media": result["total_media"],
                    "total_documents": result["total_documents"],
                },
            }
        except Exception as error:
            logger.exception("Google Drive index refresh failed.")
            _sync_status["status"] = "FAILED"
            _sync_status["error"] = str(error)
            raise GoogleDriveSyncError("Google Drive synchronisation or indexing failed.") from error

    def get_sync_status(self) -> dict:
        return {"success": True, "status": _sync_status}

    def reset_sync_status(self):
        global _sync_status
        if _sync_status["status"] == "RUNNING":
            raise GoogleDriveSyncError("Cannot reset while synchronisation is running.")
        _sync_status = {
            "status": "NOT_STARTED",
            "started_at": None,
            "completed_at": None,
            "total_files": 0,
            "total_media": 0,
            "total_documents": 0,
            "indexed_media": 0,
            "indexed_documents": 0,
            "error": None,
        }
        return self.get_sync_status()


def get_sync_service(db=None):
    return SyncService(db)
