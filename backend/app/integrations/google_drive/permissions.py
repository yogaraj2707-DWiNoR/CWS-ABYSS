"""
CWS Media & Information Hub
File: permissions.py

Checks Google Drive file permissions.
"""

import logging

from app.integrations.google_drive.drive_service import (
    GoogleDriveService
)


logger = logging.getLogger(__name__)


class GoogleDrivePermissionError(Exception):
    """Raised when Drive permission verification fails."""
    pass


class GoogleDrivePermissionService:
    """Checks whether a user can access a Drive file."""

    def __init__(self):

        self.drive_service = GoogleDriveService()

    # -----------------------------------------
    # GET USER GOOGLE EMAIL
    # -----------------------------------------

    @staticmethod
    def get_user_email(user) -> str | None:

        return getattr(
            user,
            "google_email",
            None
        )

    # -----------------------------------------
    # CHECK PERMISSION
    # -----------------------------------------

    def has_file_access(
        self,
        user,
        drive_file_id: str
    ) -> bool:

        if not user or not getattr(user, "is_active", False):
            return False

        user_email = self.get_user_email(user)

        if not user_email:
            return False

        user_email = user_email.lower().strip()

        try:

            permissions = self.drive_service.get_file_permissions(
                drive_file_id
            )

            for permission in permissions:

                if permission.get("deleted"):
                    continue

                permission_type = permission.get("type")

                role = permission.get("role")

                if role not in (
                    "owner",
                    "organizer",
                    "fileOrganizer",
                    "writer",
                    "commenter",
                    "reader"
                ):
                    continue

                # Direct user permission.

                if permission_type == "user":

                    email = permission.get(
                        "emailAddress",
                        ""
                    ).lower().strip()

                    if email == user_email:
                        return True

                # Domain-wide permission.

                if permission_type == "domain":

                    domain = permission.get(
                        "domain",
                        ""
                    ).lower().strip()

                    if (
                        domain
                        and user_email.endswith("@" + domain)
                    ):
                        return True

                # Anyone permission is intentionally
                # not treated as an automatic grant here.
                # Public sharing requires a separate policy.

            return False

        except Exception:

            logger.exception(
                "Google Drive permission check failed."
            )

            return False

    # -----------------------------------------
    # REQUIRE ACCESS
    # -----------------------------------------

    def require_file_access(
        self,
        user,
        drive_file_id: str
    ) -> bool:

        if not self.has_file_access(
            user,
            drive_file_id
        ):

            raise GoogleDrivePermissionError(
                "User is not authorised to access this Drive file."
            )

        return True


def get_drive_permission_service():

    return GoogleDrivePermissionService()