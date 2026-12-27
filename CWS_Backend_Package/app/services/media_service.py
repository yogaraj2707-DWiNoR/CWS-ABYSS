
"""
Media Service

Handles application-level operations for wildlife media.
"""

from typing import Dict, Any
from sqlalchemy.orm import Session

from app.repositories.media_repository import MediaRepository


class MediaService:

    def __init__(self, db: Session):
        self.repository = MediaRepository(db)

    def create_media(self, media_data: Dict[str, Any]):
        return self.repository.create(media_data)

    def get_media(self, media_id: int):
        media = self.repository.get_by_id(media_id)

        if not media:
            raise ValueError("Media not found.")

        return media

    def get_media_by_drive_id(self, drive_file_id: str):
        return self.repository.get_by_drive_id(drive_file_id)

    def get_all_media(self, skip: int = 0, limit: int = 20):
        return self.repository.get_all(
            skip=skip,
            limit=limit
        )

    def search_media(self, filters: Dict[str, Any]):
        query = filters.get("query")
        species = filters.get("species")
        location = filters.get("location")
        media_type = filters.get("media_type")
        photographer = filters.get("photographer")

        if query:
            return self.repository.search_by_name(query)

        if species:
            return self.repository.get_by_species(species)

        if location:
            return self.repository.get_by_location(location)

        if media_type:
            return self.repository.get_by_media_type(media_type)

        if photographer:
            return self.repository.get_by_photographer(photographer)

        return self.get_all_media()

    def update_media(self, media_id: int, update_data: Dict[str, Any]):
        media = self.repository.update(media_id, update_data)

        if not media:
            raise ValueError("Media not found.")

        return media

    def delete_media(self, media_id: int):
        deleted = self.repository.delete(media_id)

        if not deleted:
            raise ValueError("Media not found.")

        return {
            "message": "Media index record deleted successfully."
        }

    def get_recent_media(self, limit: int = 10):
        return self.repository.get_recent(limit)

    def get_media_count(self):
        return self.repository.count()
