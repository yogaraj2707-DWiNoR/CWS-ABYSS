"""
CWS Media & Information Hub
File: permissions.py

Role-based and resource access control.
"""

from enum import Enum
from typing import Callable, Optional

from fastapi import HTTPException, status


# -----------------------------------------
# USER ROLES
# -----------------------------------------

class UserRole(str, Enum):

    ADMIN = "admin"

    STAFF = "staff"

    VIEWER = "viewer"


# -----------------------------------------
# ROLE VALIDATION
# -----------------------------------------

def get_user_role(user) -> Optional[str]:
    """
    Retrieve the user's role.
    """

    role = getattr(user, "role", None)

    if isinstance(role, Enum):
        return role.value

    return role


def has_role(user, allowed_roles: list[str]) -> bool:
    """
    Check whether a user has one of the allowed roles.
    """

    if not user:
        return False

    if not getattr(user, "is_active", False):
        return False

    return get_user_role(user) in allowed_roles


# -----------------------------------------
# ADMINISTRATOR ACCESS
# -----------------------------------------

def is_admin(user) -> bool:
    """
    Check administrator privileges.
    """

    return has_role(
        user,
        [UserRole.ADMIN.value]
    )


def require_admin(user):
    """
    Raise an exception if the user is not an administrator.
    """

    if not is_admin(user):

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator permission required."
        )

    return True


# -----------------------------------------
# STAFF ACCESS
# -----------------------------------------

def require_staff(user):
    """
    Allow administrators and staff.
    """

    if not has_role(
        user,
        [
            UserRole.ADMIN.value,
            UserRole.STAFF.value
        ]
    ):

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Staff permission required."
        )

    return True


# -----------------------------------------
# RESOURCE OWNERSHIP
# -----------------------------------------

def can_access_owned_resource(
    user,
    resource,
    owner_field: str = "user_id"
) -> bool:
    """
    Check whether the user owns a resource.

    Administrators can pass the ownership check,
    but must still satisfy any applicable Drive
    permissions.
    """

    if not user or not resource:
        return False

    if not getattr(user, "is_active", False):
        return False

    if is_admin(user):
        return True

    owner_id = getattr(resource, owner_field, None)

    return (
        owner_id is not None
        and str(owner_id) == str(user.id)
    )


# -----------------------------------------
# GOOGLE DRIVE ACCESS
# -----------------------------------------

def ensure_drive_file_access(
    user,
    drive_file_id: str,
    permission_checker: Callable
):
    """
    Confirm that a user can access a Google Drive file.

    permission_checker must be connected to the
    Google Drive integration and return True only
    when access has been confirmed.

    Access is denied if the check fails.
    """

    if not user or not getattr(user, "is_active", False):

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Active user access required."
        )

    if not drive_file_id:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Drive file ID is required."
        )

    try:

        permitted = permission_checker(
            user=user,
            drive_file_id=drive_file_id
        )

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to verify Google Drive permissions."
        )

    if not permitted:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this file."
        )

    return True


# -----------------------------------------
# GENERAL RESOURCE ACCESS
# -----------------------------------------

def require_active_user(user):

    if not user or not getattr(user, "is_active", False):

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Active account required."
        )

    return user