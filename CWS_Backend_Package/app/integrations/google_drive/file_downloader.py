"""
CWS Media & Information Hub
File: file_downloader.py

Downloads and exports Google Drive files.
"""

import logging
import re

from pathlib import Path

from googleapiclient.http import MediaIoBaseDownload

from app.integrations.google_drive.client import (
    get_drive_client
)


logger = logging.getLogger(__name__)


class GoogleDriveDownloadError(Exception):
    """Raised when downloading a Drive file fails."""
    pass


class GoogleDriveDownloader:
    """Downloads files from Google Drive."""

    GOOGLE_EXPORT_TYPES = {

        "application/vnd.google-apps.document":
            "application/pdf",

        "application/vnd.google-apps.spreadsheet":
            "text/csv",

        "application/vnd.google-apps.presentation":
            "application/pdf"

    }

    def __init__(self):

        self.client = get_drive_client()

    # -----------------------------------------
    # SAFE FILE NAME
    # -----------------------------------------

    @staticmethod
    def safe_filename(filename: str) -> str:

        filename = Path(filename).name

        filename = re.sub(
            r"[^a-zA-Z0-9._-]",
            "_",
            filename
        )

        return filename or "downloaded_file"

    # -----------------------------------------
    # DOWNLOAD FILE
    # -----------------------------------------

    def download_file(
        self,
        file_id: str,
        destination: str,
        filename: str
    ) -> str:

        if not file_id:
            raise ValueError("File ID is required.")

        safe_name = self.safe_filename(filename)

        destination_path = Path(destination).resolve()

        destination_path.mkdir(
            parents=True,
            exist_ok=True
        )

        file_path = (
            destination_path / safe_name
        ).resolve()

        if destination_path not in file_path.parents:

            raise GoogleDriveDownloadError(
                "Invalid download destination."
            )

        request = self.client.files().get_media(
            fileId=file_id,
            supportsAllDrives=True
        )

        try:

            with open(file_path, "wb") as file_handle:

                downloader = MediaIoBaseDownload(
                    file_handle,
                    request
                )

                done = False

                while not done:

                    status, done = downloader.next_chunk()

                    if status:

                        logger.info(
                            "Download progress: %.2f%%",
                            status.progress() * 100
                        )

            logger.info(
                "Downloaded Google Drive file: %s",
                safe_name
            )

            return str(file_path)

        except Exception:

            if file_path.exists():
                file_path.unlink()

            logger.exception(
                "Google Drive file download failed."
            )

            raise GoogleDriveDownloadError(
                "Unable to download Google Drive file."
            )

    # -----------------------------------------
    # EXPORT GOOGLE WORKSPACE FILE
    # -----------------------------------------

    def export_google_file(
        self,
        file_id: str,
        destination: str,
        filename: str,
        mime_type: str = "application/pdf"
    ) -> str:

        if not file_id:
            raise ValueError("File ID is required.")

        safe_name = self.safe_filename(filename)

        destination_path = Path(destination).resolve()

        destination_path.mkdir(
            parents=True,
            exist_ok=True
        )

        file_path = (
            destination_path / safe_name
        ).resolve()

        if destination_path not in file_path.parents:

            raise GoogleDriveDownloadError(
                "Invalid export destination."
            )

        request = self.client.files().export(

            fileId=file_id,

            mimeType=mime_type

        )

        try:

            response = request.execute()

            with open(file_path, "wb") as file_handle:

                file_handle.write(response)

            logger.info(
                "Exported Google Workspace file: %s",
                safe_name
            )

            return str(file_path)

        except Exception:

            if file_path.exists():
                file_path.unlink()

            logger.exception(
                "Google Workspace export failed."
            )

            raise GoogleDriveDownloadError(
                "Unable to export Google Workspace file."
            )

    # -----------------------------------------
    # DOWNLOAD OR EXPORT AUTOMATICALLY
    # -----------------------------------------

    def retrieve_file(
        self,
        file_id: str,
        destination: str,
        filename: str,
        mime_type: str
    ) -> str:

        if mime_type in self.GOOGLE_EXPORT_TYPES:

            export_type = self.GOOGLE_EXPORT_TYPES[
                mime_type
            ]

            suffix = {
                "application/pdf": ".pdf",
                "text/csv": ".csv"
            }.get(export_type, ".bin")

            export_name = (
                Path(filename).stem + suffix
            )

            return self.export_google_file(

                file_id=file_id,

                destination=destination,

                filename=export_name,

                mime_type=export_type

            )

        return self.download_file(

            file_id=file_id,

            destination=destination,

            filename=filename

        )


def get_drive_downloader():

    return GoogleDriveDownloader()