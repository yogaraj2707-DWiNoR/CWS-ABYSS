"""
Collection Service

Handles application-level collection operations.
"""

from typing import Dict, Any

from sqlalchemy.orm import Session

from app.repositories.collection_repository import CollectionRepository
from app.repositories.media_repository import MediaRepository
from app.repositories.document_repository import DocumentRepository


class CollectionService:

    def __init__(self, db: Session):

        self.collection_repository = CollectionRepository(db)

        self.media_repository = MediaRepository(db)

        self.document_repository = DocumentRepository(db)

    def create_collection(
        self,
        owner_id: int,
        collection_data: Dict[str, Any],
    ):

        collection_data = dict(collection_data)

        collection_data["owner_id"] = owner_id

        collection_data.setdefault("media_ids", [])

        collection_data.setdefault("document_ids", [])

        return self.collection_repository.create(collection_data)

    def get_collection(self, collection_id: int):

        collection = self.collection_repository.get_by_id(
            collection_id
        )

        if not collection:
            raise ValueError("Collection not found.")

        return collection

    def get_user_collections(self, owner_id: int):

        return self.collection_repository.get_by_owner(owner_id)

    def update_collection(
        self,
        collection_id: int,
        owner_id: int,
        update_data: Dict[str, Any],
    ):

        collection = self.get_collection(collection_id)

        if collection.owner_id != owner_id:
            raise PermissionError(
                "You cannot modify this collection."
            )

        return self.collection_repository.update(
            collection_id,
            update_data,
        )

    def add_media(
        self,
        collection_id: int,
        owner_id: int,
        media_id: int,
    ):

        collection = self.get_collection(collection_id)

        if collection.owner_id != owner_id:
            raise PermissionError(
                "You cannot modify this collection."
            )

        media = self.media_repository.get_by_id(media_id)

        if not media:
            raise ValueError("Media not found.")

        media_ids = list(collection.media_ids or [])

        if media_id not in media_ids:
            media_ids.append(media_id)

        return self.collection_repository.update(
            collection_id,
            {"media_ids": media_ids},
        )

    def add_document(
        self,
        collection_id: int,
        owner_id: int,
        document_id: int,
    ):

        collection = self.get_collection(collection_id)

        if collection.owner_id != owner_id:
            raise PermissionError(
                "You cannot modify this collection."
            )

        document = self.document_repository.get_by_id(document_id)

        if not document:
            raise ValueError("Document not found.")

        document_ids = list(collection.document_ids or [])

        if document_id not in document_ids:
            document_ids.append(document_id)

        return self.collection_repository.update(
            collection_id,
            {"document_ids": document_ids},
        )

    def remove_media(
        self,
        collection_id: int,
        owner_id: int,
        media_id: int,
    ):

        collection = self.get_collection(collection_id)

        if collection.owner_id != owner_id:
            raise PermissionError(
                "You cannot modify this collection."
            )

        media_ids = list(collection.media_ids or [])

        if media_id in media_ids:
            media_ids.remove(media_id)

        return self.collection_repository.update(
            collection_id,
            {"media_ids": media_ids},
        )

    def remove_document(
        self,
        collection_id: int,
        owner_id: int,
        document_id: int,
    ):

        collection = self.get_collection(collection_id)

        if collection.owner_id != owner_id:
            raise PermissionError(
                "You cannot modify this collection."
            )

        document_ids = list(collection.document_ids or [])

        if document_id in document_ids:
            document_ids.remove(document_id)

        return self.collection_repository.update(
            collection_id,
            {"document_ids": document_ids},
        )

    def delete_collection(
        self,
        collection_id: int,
        owner_id: int,
    ):

        collection = self.get_collection(collection_id)

        if collection.owner_id != owner_id:
            raise PermissionError(
                "You cannot delete this collection."
            )

        self.collection_repository.delete(collection_id)

        return {
            "message": "Collection deleted successfully."
        }