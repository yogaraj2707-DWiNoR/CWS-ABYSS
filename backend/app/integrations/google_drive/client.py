"""
CWS Media & Information Hub
File: client.py

Creates and manages the Google Drive API client.
"""

import logging
from functools import lru_cache

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.integrations.google_drive.authentication import (
    get_google_credentials,
    GoogleDriveAuthenticationError
)


logger = logging.getLogger(__name__)


class GoogleDriveClientError(Exception):
    """Raised when Google Drive client creation fails."""
    pass


@lru_cache(maxsize=1)
def get_drive_client():
    """
    Create a reusable Google Drive API client.
    """

    try:

        credentials = get_google_credentials()

        drive_client = build(

            "drive",

            "v3",

            credentials=credentials,

            cache_discovery=False

        )

        logger.info(
            "Google Drive API client initialized successfully."
        )

        return drive_client

    except GoogleDriveAuthenticationError:
        raise

    except Exception:

        logger.exception(
            "Google Drive client initialization failed."
        )

        raise GoogleDriveClientError(
            "Unable to initialize Google Drive client."
        )


def close_drive_client():
    """
    Clear the cached Drive client.

    Google API discovery clients do not require a separate
    database-style connection shutdown.
    """

    get_drive_client.cache_clear()

    logger.info(
        "Google Drive client cache cleared."
    )