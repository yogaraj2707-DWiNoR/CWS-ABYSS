
from datetime import datetime, timezone
from typing import Dict, Any

from sqlalchemy.orm import Session

from app.models.metadata import MetadataRecord


class MetadataService:

    def __init__(self, db: Session):
        self.db = db

    def create_metadata(self, metadata_data: Dict[str, Any]):
        media_id = metadata_data.get("media_id")
        document_id = metadata_data.get("document_id")

        if bool(media_id) == bool(document_id):
            raise ValueError(
                "Metadata must belong to exactly one media "
                "record or document."
            )

        metadata = MetadataRecord(**metadata_data)
        self.db.add(metadata)
        self.db.commit()
        self.db.refresh(metadata)
        return metadata

    def get_metadata(self, metadata_id: int):
        return (
            self.db.query(MetadataRecord)
            .filter(MetadataRecord.id == metadata_id)
            .first()
        )

    def get_media_metadata(self, media_id: int):
        return (
            self.db.query(MetadataRecord)
            .filter(MetadataRecord.media_id == media_id)
            .all()
        )

    def get_document_metadata(self, document_id: int):
        return (
            self.db.query(MetadataRecord)
            .filter(MetadataRecord.document_id == document_id)
            .all()
        )

    def update_metadata(
        self,
        metadata_id: int,
        update_data: Dict[str, Any],
    ):
        metadata = self.get_metadata(metadata_id)

        if not metadata:
            raise ValueError("Metadata record not found.")

        protected_fields = {
            "id",
            "media_id",
            "document_id",
            "is_verified",
            "verified_by",
            "verified_at",
        }

        for field, value in update_data.items():
            if hasattr(metadata, field) and field not in protected_fields:
                setattr(metadata, field, value)

        self.db.commit()
        self.db.refresh(metadata)
        return metadata

    def verify_metadata(self, metadata_id: int, verified_by: int):
        metadata = self.get_metadata(metadata_id)

        if not metadata:
            raise ValueError("Metadata record not found.")

        metadata.is_verified = True
        metadata.verified_by = verified_by
        metadata.verified_at = datetime.now(timezone.utc)

        self.db.commit()
        self.db.refresh(metadata)
        return metadata

    def get_pending_metadata(self):
        return (
            self.db.query(MetadataRecord)
            .filter(MetadataRecord.is_verified == False)
            .all()
        )

    def delete_metadata(self, metadata_id: int):
        metadata = self.get_metadata(metadata_id)

        if not metadata:
            raise ValueError("Metadata record not found.")

        self.db.delete(metadata)
        self.db.commit()

        return {"message": "Metadata deleted successfully."}
