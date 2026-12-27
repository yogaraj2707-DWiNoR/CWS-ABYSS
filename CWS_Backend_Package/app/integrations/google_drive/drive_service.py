"""
CWS Media & Information Hub
File: drive_service.py

Core Google Drive file and folder operations.
"""

import logging
from typing import Optional

from googleapiclient.errors import HttpError

from app.integrations.google_drive.client import (
    get_drive_client
)


logger = logging.getLogger(__name__)


class GoogleDriveServiceError(Exception):
    """Raised when a Drive operation fails."""
    pass


class GoogleDriveService:
    """Provides Google Drive file operations."""

    def __init__(self):

        self.client = get_drive_client()

    # -----------------------------------------
    # GET FILE DETAILS
    # -----------------------------------------

    def get_file(
        self,
        file_id: str
    ) -> Optional[dict]:

        if not file_id:
            raise ValueError("File ID is required.")

        try:

            result = self.client.files().get(

                fileId=file_id,

                supportsAllDrives=True,

                fields=(
                    "id,name,mimeType,size,description,"
                    "createdTime,modifiedTime,webViewLink,"
                    "parents,trashed,driveId,owners"
                )

            ).execute()

            return result

        except HttpError as error:

            if error.resp.status == 404:
                return None

            logger.exception(
                "Unable to retrieve Drive file."
            )

            raise GoogleDriveServiceError(
                "Google Drive file retrieval failed."
            )

    # -----------------------------------------
    # GET FOLDER DETAILS
    # -----------------------------------------

    def get_folder(
        self,
        folder_id: str
    ) -> Optional[dict]:

        folder = self.get_file(folder_id)

        if not folder:
            return None

        if folder.get("mimeType") != "application/vnd.google-apps.folder":
            return None

        return folder

    # -----------------------------------------
    # LIST FILES
    # -----------------------------------------

    def list_files(
        self,
        folder_id: Optional[str] = None,
        page_size: int = 100,
        page_token: Optional[str] = None,
        drive_id: Optional[str] = None
    ) -> dict:

        query_parts = [
            "trashed = false"
        ]

        if folder_id:

            query_parts.append(
                f"'{folder_id}' in parents"
            )

        query = " and ".join(query_parts)

        try:

            arguments = {

                "q": query,

                "pageSize": min(max(page_size, 1), 1000),

                "pageToken": page_token,

                "orderBy": "modifiedTime desc",

                "fields": (
                    "nextPageToken,"
                    "files(id,name,mimeType,size,description,"
                    "createdTime,modifiedTime,webViewLink,"
                    "parents,trashed,driveId,owners)"
                ),

                "supportsAllDrives": True,

                "includeItemsFromAllDrives": True

            }

            if drive_id:

                arguments["corpora"] = "drive"

                arguments["driveId"] = drive_id

            result = self.client.files().list(
                **arguments
            ).execute()

            return result

        except HttpError:

            logger.exception(
                "Google Drive file listing failed."
            )

            raise GoogleDriveServiceError(
                "Unable to list Google Drive files."
            )

    # -----------------------------------------
    # GET ALL FILES WITH PAGINATION
    # -----------------------------------------

    def list_all_files(
        self,
        folder_id: Optional[str] = None,
        drive_id: Optional[str] = None
    ) -> list[dict]:

        files = []

        page_token = None

        while True:

            result = self.list_files(

                folder_id=folder_id,

                page_size=1000,

                page_token=page_token,

                drive_id=drive_id

            )

            files.extend(
                result.get("files", [])
            )

            page_token = result.get(
                "nextPageToken"
            )

            if not page_token:
                break

        return files

    # -----------------------------------------
    # GET FILE PERMISSIONS
    # -----------------------------------------

    def get_file_permissions(
        self,
        file_id: str
    ) -> list[dict]:

        try:

            result = self.client.permissions().list(

                fileId=file_id,

                supportsAllDrives=True,

                fields=(
                    "permissions(id,type,emailAddress,"
                    "domain,role,deleted,"
                    "permissionDetails)"
                )

            ).execute()

            return result.get(
                "permissions",
                []
            )

        except HttpError:

            logger.exception(
                "Unable to retrieve file permissions."
            )

            raise GoogleDriveServiceError(
                "Unable to retrieve Google Drive permissions."
            )

    # -----------------------------------------
    # CHECK FILE EXISTENCE
    # -----------------------------------------

    def file_exists(
        self,
        file_id: str
    ) -> bool:

        return self.get_file(file_id) is not None

    # -----------------------------------------
    # GET ORIGINAL FILE LINK
    # -----------------------------------------

    def get_file_link(
        self,
        file_id: str
    ) -> Optional[str]:

        file_data = self.get_file(file_id)

        if not file_data:
            return None

        return file_data.get("webViewLink")


def get_drive_service():

    return GoogleDriveService()