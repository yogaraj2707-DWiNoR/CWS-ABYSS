
"""
CWS Media & Information Hub
File: sync_service.py

Coordinates Google Drive scanning and synchronisation.
"""

import logging
from datetime import datetime, timezone
from typing import Optional

from app.core.config import settings

from app.integrations.google_drive.file_scanner import (
    GoogleDriveScanner
)


logger = logging.getLogger(__name__)


# Temporary status storage.
# Replace with persistent database records later.

_sync_status = {
    "status": "NOT_STARTED",
    "started_at": None,
    "completed_at": None,
    "total_files": 0,
    "total_media": 0,
    "total_documents": 0,
    "error": None
}


class GoogleDriveSyncError(Exception):
    """Raised when synchronisation fails."""
    pass


class SyncService:
    """Coordinates Google Drive scanning."""

    def __init__(self, db=None):
        self.db = db
        self.scanner = None

    # -----------------------------------------
    # START SYNCHRONISATION
    # -----------------------------------------

    def start_sync(
        self,
        initiated_by: Optional[str] = None
    ) -> dict:

        global _sync_status

        root_folder_id = (
            settings.GOOGLE_DRIVE_ROOT_FOLDER_ID
        )

        if not root_folder_id:
            raise GoogleDriveSyncError(
                "Google Drive root folder ID is not configured."
            )

        if _sync_status["status"] == "RUNNING":
            return {
                "success": False,
                "message": "A synchronisation is already running.",
                "status": _sync_status
            }

        started_at = datetime.now(
            timezone.utc
        ).isoformat()

        _sync_status = {
            "status": "RUNNING",
            "started_at": started_at,
            "completed_at": None,
            "total_files": 0,
            "total_media": 0,
            "total_documents": 0,
            "error": None
        }

        logger.info(
            "Google Drive sync started by %s",
            initiated_by or "system"
        )

        try:

            # Initialize Google Drive only when sync starts.
            self.scanner = GoogleDriveScanner()

            result = self.scanner.scan_and_categorise(
                folder_id=root_folder_id
            )

            completed_at = datetime.now(
                timezone.utc
            ).isoformat()

            _sync_status = {
                "status": "COMPLETED",
                "started_at": started_at,
                "completed_at": completed_at,
                "total_files": result["total_files"],
                "total_media": result["total_media"],
                "total_documents": result["total_documents"],
                "error": None
            }

            logger.info(
                "Google Drive scan completed. "
                "Files: %s, Media: %s, Documents: %s",
                result["total_files"],
                result["total_media"],
                result["total_documents"]
            )

            return {
                "success": True,
                "message": "Google Drive scan completed.",
                "status": _sync_status,
                "scan_result": result
            }

        except Exception as error:

            logger.exception(
                "Google Drive synchronisation failed."
            )

            _sync_status["status"] = "FAILED"
            _sync_status["error"] = (
                "Google Drive scan failed."
            )

            raise GoogleDriveSyncError(
                "Google Drive synchronisation failed."
            ) from error

    # -----------------------------------------
    # GET SYNCHRONISATION STATUS
    # -----------------------------------------

    def get_sync_status(self) -> dict:

        return {
            "success": True,
            "status": _sync_status
        }

    # -----------------------------------------
    # RESET SYNCHRONISATION STATUS
    # -----------------------------------------

    def reset_sync_status(self):

        global _sync_status

        if _sync_status["status"] == "RUNNING":
            raise GoogleDriveSyncError(
                "Cannot reset while synchronisation is running."
            )

        _sync_status = {
            "status": "NOT_STARTED",
            "started_at": None,
            "completed_at": None,
            "total_files": 0,
            "total_media": 0,
            "total_documents": 0,
            "error": None
        }

        return self.get_sync_status()


def get_sync_service(db=None):

    return SyncService(db)
