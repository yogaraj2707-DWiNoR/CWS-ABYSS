"""
Collection Repository

Handles database operations for collections.

Collections allow users to organise related media
and documents into useful groups.
"""

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.collection import Collection


class CollectionRepository:
    """Database operations for collections."""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        collection_data: Dict[str, Any],
    ) -> Collection:
        """Create a new collection."""

        collection = Collection(**collection_data)

        self.db.add(collection)
        self.db.commit()
        self.db.refresh(collection)

        return collection

    def get_by_id(
        self,
        collection_id: int,
    ) -> Optional[Collection]:
        """Retrieve a collection by database ID."""

        return (
            self.db.query(Collection)
            .filter(Collection.id == collection_id)
            .first()
        )

    def get_by_owner(
        self,
        owner_id: int,
    ) -> List[Collection]:
        """Retrieve collections belonging to a user."""

        return (
            self.db.query(Collection)
            .filter(Collection.owner_id == owner_id)
            .all()
        )

    def get_by_name(
        self,
        name: str,
        owner_id: int,
    ) -> Optional[Collection]:
        """Find a collection by name and owner."""

        return (
            self.db.query(Collection)
            .filter(
                Collection.name == name,
                Collection.owner_id == owner_id,
            )
            .first()
        )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 50,
    ) -> List[Collection]:
        """Retrieve collections with pagination."""

        return (
            self.db.query(Collection)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update(
        self,
        collection_id: int,
        update_data: Dict[str, Any],
    ) -> Optional[Collection]:
        """Update collection information."""

        collection = self.get_by_id(collection_id)

        if not collection:
            return None

        protected_fields = {
            "id",
            "owner_id",
        }

        for field, value in update_data.items():
            if (
                hasattr(collection, field)
                and field not in protected_fields
            ):
                setattr(collection, field, value)

        self.db.commit()
        self.db.refresh(collection)

        return collection

    def delete(self, collection_id: int) -> bool:
        """Delete a collection record."""

        collection = self.get_by_id(collection_id)

        if not collection:
            return False

        self.db.delete(collection)
        self.db.commit()

        return True

    def count(self) -> int:
        """Return the total number of collections."""

        return self.db.query(Collection).count()