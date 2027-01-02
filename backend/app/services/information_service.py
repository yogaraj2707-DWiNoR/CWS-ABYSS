"""
Information Service

Handles document discovery, information retrieval,
and approved-document evidence-based question answering.
"""

from typing import Dict, Any, Optional

from sqlalchemy.orm import Session

from app.repositories.document_repository import DocumentRepository
from app.search.approved_fact_lookup import ApprovedFactLookup
from app.integrations.google_drive.permissions import GoogleDrivePermissionService


class InformationService:
    """Document discovery and information retrieval service."""

    def __init__(self, db: Session):
        self.repository = DocumentRepository(db)

    def _filter_by_drive_access(self, documents, user):
        """Return only records whose original Drive file is accessible to this user.

        Missing Google identity, missing Drive IDs, or permission-check errors
        fail closed. Indexed records never grant access by themselves.
        """
        if not documents or user is None or not getattr(user, "google_email", None):
            return []
        visible = []
        try:
            permission_service = GoogleDrivePermissionService()
            for document in documents:
                drive_id = getattr(document, "google_drive_file_id", None)
                if drive_id and permission_service.has_file_access(user, drive_id):
                    visible.append(document)
        except Exception:
            # A Drive outage must not expose cached document metadata.
            return []
        return visible

    # --------------------------------------------------
    # DOCUMENT DISCOVERY
    # --------------------------------------------------

    def get_documents(
        self,
        user=None,
        skip: int = 0,
        limit: int = 20
    ):
        documents = self.repository.get_all(
            skip=skip,
            limit=limit
        )

        active_documents = [
            document for document in documents
            if document.is_active
        ]
        return self._filter_by_drive_access(active_documents, user)

    # --------------------------------------------------
    # DOCUMENT SEARCH
    # --------------------------------------------------

    def search_information(
        self,
        user=None,
        query: str = "",
        category: Optional[str] = None,
        verification_status: Optional[str] = None,
    ):
        query = (query or "").strip()

        if not query:
            results = self.repository.get_all(
                skip=0,
                limit=1000
            )
        else:
            results = self.repository.search_extracted_text(query)

        results = [
            document for document in results
            if document.is_active
        ]
        results = self._filter_by_drive_access(results, user)

        if category:
            results = [
                document for document in results
                if (document.category or "").lower()
                == category.lower()
            ]

        if verification_status:
            results = [
                document for document in results
                if (document.verification_status or "").lower()
                == verification_status.lower()
            ]

        return results

    # --------------------------------------------------
    # DOCUMENT DETAILS
    # --------------------------------------------------

    def get_document_by_id(
        self,
        document_id: int,
        user=None
    ):
        document = self.repository.get_by_id(
            int(document_id)
        )

        if not document or not document.is_active:
            return None

        if not self._filter_by_drive_access([document], user):
            return None

        return document

    # --------------------------------------------------
    # DOCUMENT VERSION HISTORY
    # --------------------------------------------------

    def get_document_versions(
        self,
        document_id: int,
        user=None
    ):
        document = self.get_document_by_id(
            document_id,
            user
        )

        if not document:
            return {
                "document_id": document_id,
                "version_history_available": False,
                "message": "Document not found.",
            }

        return {
            "document_id": document.id,
            "current_version": document.version_number,
            "version_history_available": False,
            "message": "Historical versions are not currently stored.",
        }

    # --------------------------------------------------
    # QUESTION ANSWERING — APPROVED FACT LOOKUP
    # --------------------------------------------------

    def answer_question(
        self,
        user=None,
        question: str = ""
    ):
        """Answer only from the user-approved CWS record corpus.

        This intentionally does not use the general document repository or
        the language-model Q&A service. The approved corpus manifest is the
        allowlist, and the lookup returns the exact required fallback when
        no approved record supports the query.
        """
        question = (question or "").strip()

        if not question:
            raise ValueError("Question cannot be empty.")

        return ApprovedFactLookup().answer_question(question)

    # --------------------------------------------------
    # EXISTING DOCUMENT OPERATIONS
    # --------------------------------------------------

    def create_document(
        self,
        document_data: Dict[str, Any]
    ):
        document_data = dict(document_data)

        document_data.setdefault(
            "is_verified",
            False
        )

        document_data.setdefault(
            "verification_status",
            "pending"
        )

        return self.repository.create(document_data)

    def get_document(self, document_id: int):
        document = self.repository.get_by_id(
            document_id
        )

        if not document:
            raise ValueError("Document not found.")

        return document

    def get_document_by_drive_id(
        self,
        drive_file_id: str
    ):
        return self.repository.get_by_drive_id(
            drive_file_id
        )

    def get_all_documents(
        self,
        page: int = 1,
        page_size: int = 20
    ):
        skip = (page - 1) * page_size

        return self.repository.get_all(
            skip=skip,
            limit=page_size
        )

    def search_documents(
        self,
        filters: Dict[str, Any]
    ):
        query = filters.get("query")

        if query:
            return self.repository.search_extracted_text(
                query
            )

        category = filters.get("category")

        if category:
            return self.repository.get_by_category(
                category
            )

        return self.get_all_documents()

    def get_verified_documents(self):
        return self.repository.get_verified_documents()

    def update_document(
        self,
        document_id: int,
        update_data: Dict[str, Any]
    ):
        document = self.repository.update(
            document_id,
            update_data
        )

        if not document:
            raise ValueError("Document not found.")

        return document

    def delete_document(self, document_id: int):
        deleted = self.repository.delete(
            document_id
        )

        if not deleted:
            raise ValueError("Document not found.")

        return {
            "message": "Document index record deleted successfully."
        }

    def get_recent_documents(
        self,
        limit: int = 10
    ):
        return self.repository.get_recent(limit)

    def get_document_count(self):
        return self.repository.count()
