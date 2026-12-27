"""
Document Repository

Handles database operations for indexed documents.

Stores document metadata and extracted text while
preserving references to the original Google Drive files.
"""

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.document import Document


class DocumentRepository:
    """Database operations for documents."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, document_data: Dict[str, Any]) -> Document:
        """Create a new document record."""

        document = Document(**document_data)

        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)

        return document

    def get_by_id(self, document_id: int) -> Optional[Document]:
        """Retrieve a document using its database ID."""

        return (
            self.db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

    def get_by_drive_id(
        self,
        drive_file_id: str,
    ) -> Optional[Document]:
        """Retrieve a document using its Google Drive file ID."""

        return (
            self.db.query(Document)
            .filter(
                Document.google_drive_file_id == drive_file_id
            )
            .first()
        )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 50,
    ) -> List[Document]:
        """Retrieve documents with pagination."""

        return (
            self.db.query(Document)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def search_by_title(self, title: str) -> List[Document]:
        """Search documents by title."""

        return (
            self.db.query(Document)
            .filter(Document.title.ilike(f"%{title}%"))
            .all()
        )

    def search_extracted_text(
        self,
        search_text: str,
        limit: int = 50,
    ) -> List[Document]:
        """
        Perform basic database text matching.

        For more advanced search, use the search layer
        and PostgreSQL full-text search.
        """

        return (
            self.db.query(Document)
            .filter(
                Document.extracted_text.ilike(
                    f"%{search_text}%"
                )
            )
            .limit(limit)
            .all()
        )

    def get_by_category(self, category: str) -> List[Document]:
        """Retrieve documents by category."""

        return (
            self.db.query(Document)
            .filter(Document.category == category)
            .all()
        )

    def get_verified_documents(self) -> List[Document]:
        """
        Retrieve documents marked as verified.

        Verification status must be managed by an authorised
        review workflow, not automatically assigned by AI.
        """

        return (
            self.db.query(Document)
            .filter(Document.is_verified.is_(True))
            .all()
        )

    def update(
        self,
        document_id: int,
        update_data: Dict[str, Any],
    ) -> Optional[Document]:
        """Update document metadata or extracted content."""

        document = self.get_by_id(document_id)

        if not document:
            return None

        for field, value in update_data.items():
            if hasattr(document, field) and field != "id":
                setattr(document, field, value)

        self.db.commit()
        self.db.refresh(document)

        return document

    def delete(self, document_id: int) -> bool:
        """
        Delete an indexed document record.

        This does not delete the original Drive document.
        """

        document = self.get_by_id(document_id)

        if not document:
            return False

        self.db.delete(document)
        self.db.commit()

        return True

    def count(self) -> int:
        """Return the total number of indexed documents."""

        return self.db.query(Document).count()

    def get_recent(self, limit: int = 10) -> List[Document]:
        """Retrieve recently indexed documents."""

        return (
            self.db.query(Document)
            .order_by(Document.created_at.desc())
            .limit(limit)
            .all()
        )