"""
User Repository

Handles database operations for application users.

Authentication and password verification belong
in the security and authentication service layers.
"""

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    """Database operations for users."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, user_data: Dict[str, Any]) -> User:
        """
        Create a new user.

        Password hashing must happen before this method
        is called. Never store plain-text passwords.
        """

        user = User(**user_data)

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Retrieve a user by database ID."""

        return (
            self.db.query(User)
            .filter(User.id == user_id)
            .first()
        )

    def get_by_email(self, email: str) -> Optional[User]:
        """Retrieve a user using their email address."""

        return (
            self.db.query(User)
            .filter(User.email == email)
            .first()
        )

    def get_by_google_email(
        self,
        google_email: str,
    ) -> Optional[User]:
        """Retrieve a user using their Google account email."""

        return (
            self.db.query(User)
            .filter(User.google_email == google_email)
            .first()
        )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 50,
    ) -> List[User]:
        """Retrieve users with pagination."""

        return (
            self.db.query(User)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_active_users(self) -> List[User]:
        """Retrieve active user accounts."""

        return (
            self.db.query(User)
            .filter(User.is_active.is_(True))
            .all()
        )

    def update(
        self,
        user_id: int,
        update_data: Dict[str, Any],
    ) -> Optional[User]:
        """Update user information."""

        user = self.get_by_id(user_id)

        if not user:
            return None

        protected_fields = {
            "id",
            "hashed_password",
        }

        for field, value in update_data.items():
            if (
                hasattr(user, field)
                and field not in protected_fields
            ):
                setattr(user, field, value)

        self.db.commit()
        self.db.refresh(user)

        return user

    def deactivate(self, user_id: int) -> bool:
        """Deactivate a user account without deleting its record."""

        user = self.get_by_id(user_id)

        if not user:
            return False

        user.is_active = False

        self.db.commit()

        return True

    def delete(self, user_id: int) -> bool:
        """Delete a user record."""

        user = self.get_by_id(user_id)

        if not user:
            return False

        self.db.delete(user)
        self.db.commit()

        return True

    def count(self) -> int:
        """Return the total number of registered users."""

        return self.db.query(User).count()