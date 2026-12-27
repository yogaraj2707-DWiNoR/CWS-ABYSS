"""
Information Service

Handles document discovery, information retrieval,
and evidence-based question answering.
"""

import re
from typing import Dict, Any, Optional

from sqlalchemy.orm import Session

from app.repositories.document_repository import DocumentRepository
from app.ai.document_qa import DocumentQAService


class InformationService:
    """Document discovery and information retrieval service."""

    def __init__(self, db: Session):
        self.repository = DocumentRepository(db)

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

        return [
            document for document in documents
            if document.is_active
        ]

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
    # QUESTION ANSWERING
    # --------------------------------------------------

    def answer_question(
        self,
        user=None,
        question: str = ""
    ):
        """
        Find relevant indexed documents and generate
        an answer supported by matching source evidence.
        """

        question = (question or "").strip()

        if not question:
            raise ValueError("Question cannot be empty.")

        # Words that generally do not help document retrieval.
        stop_words = {
            "what", "when", "where", "which", "who",
            "whom", "why", "how", "does", "did",
            "are", "is", "was", "were", "the",
            "a", "an", "and", "or", "of",
            "in", "on", "at", "to", "for",
            "from", "with", "about", "can",
            "could", "would", "should", "tell",
            "me", "please", "do", "this", "that",
            "these", "those", "it", "its"
        }

        # Extract useful words from the question.
        words = re.findall(
            r"[a-zA-Z0-9]+",
            question.lower()
        )

        keywords = []

        for word in words:
            if len(word) >= 3 and word not in stop_words:
                if word not in keywords:
                    keywords.append(word)

        if not keywords:
            return {
                "answer": "I do not know.",
                "facts": [],
                "sources": [],
                "verification_status": "NO_EVIDENCE",
            }

        # Search documents using individual keywords.
        found_documents = {}

        for keyword in keywords[:10]:

            matches = self.repository.search_extracted_text(
                keyword,
                limit=50
            )

            for document in matches:

                if not document.is_active:
                    continue

                found_documents[document.id] = document

        # Rank documents according to matching keywords.
        ranked_documents = []

        for document in found_documents.values():

            content = (
                document.extracted_text or ""
            ).lower()

            score = sum(
                1
                for keyword in keywords
                if keyword in content
            )

            if score > 0:
                ranked_documents.append(
                    (score, document)
                )

        ranked_documents.sort(
            key=lambda item: item[0],
            reverse=True
        )

        # Use the ten most relevant documents.
        selected_documents = [
            document
            for score, document in ranked_documents[:10]
        ]

        if not selected_documents:
            return {
                "answer": "I do not know.",
                "facts": [],
                "sources": [],
                "verification_status": "NO_EVIDENCE",
            }

        # Prepare source content and original document details.
        source_documents = []

        for document in selected_documents:

            source_documents.append({
                "document_id": document.id,

                "document_name": (
                    document.title
                    or document.filename
                    or "Untitled document"
                ),

                "document_date": (
                    document.drive_modified_at
                    or document.created_at
                ),

                "source_link": document.google_drive_url,

                "content": (
                    document.extracted_text or ""
                ),
            })

        # Generate an evidence-backed answer.
        qa_service = DocumentQAService()

        return qa_service.answer_question(
            question=question,
            documents=source_documents
        )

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