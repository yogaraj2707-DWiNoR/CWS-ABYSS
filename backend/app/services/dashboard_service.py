
"""
Dashboard Service

Provides aggregated information for the CWS dashboard.
"""

from sqlalchemy.orm import Session

from app.repositories.media_repository import MediaRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.collection_repository import CollectionRepository


class DashboardService:

    def __init__(self, db: Session):
        self.media_repository = MediaRepository(db)
        self.document_repository = DocumentRepository(db)
        self.collection_repository = CollectionRepository(db)

    def get_dashboard_statistics(self, user=None):
        return {
            "total_media": self.media_repository.count(),
            "total_documents": self.document_repository.count(),
            "total_collections": self.collection_repository.count(),
        }

    def get_statistics(self, user=None):
        return self.get_dashboard_statistics(user=user)

    def get_recent_media(self, user=None, limit: int = 8):
        return self.media_repository.get_recent(limit)

    def get_recent_documents(self, user=None, limit: int = 5):
        return self.document_repository.get_recent(limit)

    def get_information_highlights(self, user=None, limit: int = 5):
        documents = self.get_recent_documents(
            user=user,
            limit=limit
        )

        return [
            document
            for document in documents
            if document.is_verified
        ]

    def get_dashboard_data(self, user=None):
        return {
            "statistics": self.get_dashboard_statistics(user=user),
            "recent_media": self.get_recent_media(user=user),
            "recent_documents": self.get_recent_documents(user=user),
        }
