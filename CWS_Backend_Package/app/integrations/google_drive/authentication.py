"""
CWS Media & Information Hub
File: authentication.py

Handles Google Drive authentication using a service account.
"""

import logging
from pathlib import Path

from google.oauth2 import service_account

from app.core.config import settings


logger = logging.getLogger(__name__)


# Read-only access is sufficient for indexing and downloading.
DRIVE_SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly"
]


class GoogleDriveAuthenticationError(Exception):
    """Raised when Google Drive authentication fails."""
    pass


def get_google_credentials():
    """
    Load Google service account credentials.

    The service account JSON file must be stored securely
    and must never be committed to GitHub.
    """

    credentials_path = (
        settings.GOOGLE_APPLICATION_CREDENTIALS
    )

    if not credentials_path:

        raise GoogleDriveAuthenticationError(
            "Google service account credentials path is missing."
        )

    path = Path(credentials_path)

    if not path.exists() or not path.is_file():

        raise GoogleDriveAuthenticationError(
            "Google service account credentials file was not found."
        )

    try:

        credentials = (
            service_account.Credentials.from_service_account_file(

                str(path),

                scopes=DRIVE_SCOPES

            )
        )

        logger.info(
            "Google Drive service account credentials loaded."
        )

        return credentials

    except Exception:

        logger.exception(
            "Google Drive authentication failed."
        )

        raise GoogleDriveAuthenticationError(
            "Unable to authenticate with Google Drive."
        )