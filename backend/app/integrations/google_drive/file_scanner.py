"""
CWS Media & Information Hub
File: file_scanner.py

Recursively scans authorised Google Drive folders.
"""

import logging

from typing import Optional

from app.integrations.google_drive.drive_service import (
    GoogleDriveService
)


logger = logging.getLogger(__name__)


class GoogleDriveScannerError(Exception):
    """Raised when Drive scanning fails."""
    pass


class GoogleDriveScanner:
    """Scans Google Drive folders and collects file metadata."""

    FOLDER_MIME_TYPE = "application/vnd.google-apps.folder"

    def __init__(self):

        self.drive_service = GoogleDriveService()

    # -----------------------------------------
    # SCAN SINGLE FOLDER
    # -----------------------------------------

    def scan_folder(
        self,
        folder_id: str
    ) -> list[dict]:

        if not folder_id:

            raise ValueError(
                "Root folder ID is required."
            )

        visited_folders = set()

        discovered_files = []

        self._scan_recursive(

            folder_id=folder_id,

            visited_folders=visited_folders,

            discovered_files=discovered_files

        )

        return discovered_files

    # -----------------------------------------
    # RECURSIVE SCANNING
    # -----------------------------------------

    def _scan_recursive(
        self,
        folder_id: str,
        visited_folders: set,
        discovered_files: list
    ):

        if folder_id in visited_folders:
            return

        visited_folders.add(folder_id)

        logger.info(
            "Scanning Google Drive folder: %s",
            folder_id
        )

        files = self.drive_service.list_all_files(
            folder_id=folder_id
        )

        for file_data in files:

            file_id = file_data.get("id")

            if not file_id:
                continue

            file_data["parent_folder_id"] = folder_id

            discovered_files.append(
                file_data
            )

            # Recursively scan subfolders.

            if file_data.get("mimeType") == self.FOLDER_MIME_TYPE:

                self._scan_recursive(

                    folder_id=file_id,

                    visited_folders=visited_folders,

                    discovered_files=discovered_files

                )

    # -----------------------------------------
    # FILTER MEDIA FILES
    # -----------------------------------------

    def get_media_files(
        self,
        files: list[dict]
    ) -> list[dict]:

        media_types = (
            "image/",
            "video/"
        )

        return [

            file_data

            for file_data in files

            if file_data.get(
                "mimeType",
                ""
            ).startswith(media_types)

        ]

    # -----------------------------------------
    # FILTER DOCUMENT FILES
    # -----------------------------------------

    def get_document_files(
        self,
        files: list[dict]
    ) -> list[dict]:

        document_types = {

            "application/pdf",

            "application/msword",

            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",

            "application/vnd.google-apps.document",

            "text/plain"

        }

        return [

            file_data

            for file_data in files

            if file_data.get(
                "mimeType"
            ) in document_types

        ]

    # -----------------------------------------
    # SCAN AND CATEGORISE
    # -----------------------------------------

    def scan_and_categorise(
        self,
        folder_id: str
    ) -> dict:

        all_files = self.scan_folder(folder_id)

        media_files = self.get_media_files(
            all_files
        )

        document_files = self.get_document_files(
            all_files
        )

        folders = [

            file_data

            for file_data in all_files

            if file_data.get("mimeType") == self.FOLDER_MIME_TYPE

        ]

        return {

            "total_files": len(all_files),

            "total_media": len(media_files),

            "total_documents": len(document_files),

            "total_folders": len(folders),

            "files": all_files,

            "media": media_files,

            "documents": document_files,

            "folders": folders

        }


def get_drive_scanner():

    return GoogleDriveScanner()