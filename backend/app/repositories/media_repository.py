"""
Media Repository

Handles database operations for media records.

Google Drive remains the original storage location.
This repository stores and retrieves indexed media metadata.
"""

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.media import Media


class MediaRepository:
    """Database operations for media records."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, media_data: Dict[str, Any]) -> Media:
        """Create a new media record."""

        media = Media(**media_data)

        self.db.add(media)
        self.db.commit()
        self.db.refresh(media)

        return media

    def get_by_id(self, media_id: int) -> Optional[Media]:
        """Retrieve media using its database ID."""

        return (
            self.db.query(Media)
            .filter(Media.id == media_id)
            .first()
        )

    def get_by_drive_id(self, drive_file_id: str) -> Optional[Media]:
        """Retrieve media using its Google Drive file ID."""

        return (
            self.db.query(Media)
            .filter(Media.google_drive_file_id == drive_file_id)
            .first()
        )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 50,
    ) -> List[Media]:
        """Retrieve media records with pagination."""

        return (
            self.db.query(Media)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def search_by_name(self, name: str) -> List[Media]:
        """Search media using its filename."""

        return (
            self.db.query(Media)
            .filter(Media.filename.ilike(f"%{name}%"))
            .all()
        )

    def get_by_species(self, species: str) -> List[Media]:
        """Retrieve media associated with a species."""

        return (
            self.db.query(Media)
            .filter(Media.species.ilike(f"%{species}%"))
            .all()
        )

    def get_by_location(self, location: str) -> List[Media]:
        """Retrieve media associated with a location."""

        return (
            self.db.query(Media)
            .filter(Media.location.ilike(f"%{location}%"))
            .all()
        )

    def get_by_media_type(self, media_type: str) -> List[Media]:
        """Retrieve images or videos by media type."""

        return (
            self.db.query(Media)
            .filter(Media.media_type == media_type)
            .all()
        )

    def get_by_photographer(self, photographer: str) -> List[Media]:
        """Retrieve media by photographer."""

        return (
            self.db.query(Media)
            .filter(Media.photographer.ilike(f"%{photographer}%"))
            .all()
        )

    def update(
        self,
        media_id: int,
        update_data: Dict[str, Any],
    ) -> Optional[Media]:
        """Update an existing media record."""

        media = self.get_by_id(media_id)

        if not media:
            return None

        for field, value in update_data.items():
            if hasattr(media, field) and field != "id":
                setattr(media, field, value)

        self.db.commit()
        self.db.refresh(media)

        return media

    def delete(self, media_id: int) -> bool:
        """
        Delete an indexed media record.

        This does not delete the original Google Drive file.
        """

        media = self.get_by_id(media_id)

        if not media:
            return False

        self.db.delete(media)
        self.db.commit()

        return True

    def count(self) -> int:
        """Return the total number of indexed media records."""

        return self.db.query(Media).count()

    def get_recent(self, limit: int = 10) -> List[Media]:
        """Retrieve recently indexed media."""

        return (
            self.db.query(Media)
            .order_by(Media.created_at.desc())
            .limit(limit)
            .all()
        )