"""
CWS Media & Information Hub
File: search_service.py

Handles global search across wildlife media and institutional documents.
Google Drive is the source of truth for file access. Search results are
filtered against the requesting user's current Drive permissions.
"""

from typing import Dict, Any, List, Optional

from sqlalchemy.orm import Session

from app.repositories.media_repository import MediaRepository
from app.repositories.document_repository import DocumentRepository
from app.search.keyword_search import KeywordSearch
from app.search.document_search import DocumentSearch
from app.search.ranking import SearchRanking
from app.integrations.google_drive.permissions import GoogleDrivePermissionService


class SearchService:

    def __init__(self, db: Session):
        self.media_repository = MediaRepository(db)
        self.document_repository = DocumentRepository(db)
        self.keyword_search = KeywordSearch()
        self.document_search = DocumentSearch()
        self.ranking = SearchRanking()

    def search(self, query: str, search_type: str = "all",
               filters: Optional[Dict[str, Any]] = None,
               limit: int = 50) -> List[Dict[str, Any]]:
        if not query or not query.strip():
            return []
        query = query.strip()
        if search_type == "information":
            search_type = "documents"
        if search_type not in ("all", "media", "documents"):
            raise ValueError("Invalid search type.")
        if limit < 1:
            raise ValueError("Limit must be greater than zero.")

        filters = filters or {}
        results = []

        if search_type in ("all", "media"):
            media_records = self.media_repository.get_all(skip=0, limit=1000)
            media_data = [
                self._media_to_dict(item) for item in media_records
                if item.is_active
            ]
            for item in self.keyword_search.search(query, media_data):
                result = dict(item)
                result["result_type"] = "media"
                result["_keyword_score"] = result.get("score", result.get("_keyword_score", 0))
                results.append(result)

        if search_type in ("all", "documents"):
            document_records = self.document_repository.get_all(skip=0, limit=1000)
            document_data = [
                self._document_to_dict(item) for item in document_records
                if item.is_active
            ]
            for item in self.document_search.search(query, document_data):
                result = dict(item)
                result["result_type"] = "document"
                result["_document_score"] = result.get("score", result.get("_document_score", 0))
                results.append(result)

        if filters:
            results = self._apply_filters(results, filters)
        return self.ranking.rank(records=results, limit=limit)

    def _filter_by_drive_access(self, records, user):
        """Fail closed: show a record only when the user's Drive access is confirmed."""
        if not records:
            return []
        if user is None or not getattr(user, "google_email", None):
            return []
        permission_service = GoogleDrivePermissionService()
        permitted = []
        for record in records:
            drive_id = record.get("google_drive_file_id")
            if not drive_id:
                continue
            if permission_service.has_file_access(user, drive_id):
                permitted.append(record)
        return permitted

    def global_search(self, query: str, search_type: str = "all",
                      user=None, page: int = 1, page_size: int = 20):
        if page < 1 or page_size < 1:
            raise ValueError("Invalid pagination values.")
        if page_size > 100:
            raise ValueError("Page size cannot exceed 100.")
        all_results = self.search(query=query, search_type=search_type, limit=1000)
        all_results = self._filter_by_drive_access(all_results, user)
        total = len(all_results)
        start = (page - 1) * page_size
        return {
            "query": query,
            "search_type": search_type,
            "page": page,
            "page_size": page_size,
            "total_results": total,
            "results": all_results[start:start + page_size],
        }

    def get_suggestions(self, query: str, user=None):
        if not query or len(query.strip()) < 2:
            return []
        query = query.strip().lower()
        suggestions = set()
        media_records = self.media_repository.get_all(skip=0, limit=1000)
        document_records = self.document_repository.get_all(skip=0, limit=1000)

        # Suggestions can reveal protected filenames, species, and programme names.
        # Apply the same fail-closed Drive permission check as normal search results.
        media_data = [
            self._media_to_dict(item) for item in media_records
            if item.is_active
        ]
        document_data = [
            self._document_to_dict(item) for item in document_records
            if item.is_active
        ]
        visible_media = self._filter_by_drive_access(media_data, user)
        visible_documents = self._filter_by_drive_access(document_data, user)

        for media in visible_media:
            for value in (media.get("title"), media.get("filename"), media.get("species")):
                if value and query in value.lower():
                    suggestions.add(value)
        for document in visible_documents:
            for value in (document.get("title"), document.get("category")):
                if value and query in value.lower():
                    suggestions.add(value)
        return sorted(suggestions)[:10]

    def advanced_search(self, user=None, query: Optional[str] = None,
                        species: Optional[str] = None,
                        location: Optional[str] = None,
                        programme: Optional[str] = None,
                        document_category: Optional[str] = None):
        filters = {
            key: value for key, value in {
                "species": species,
                "location": location,
                "programme": programme,
                "category": document_category,
            }.items() if value is not None
        }
        if query and query.strip():
            results = self.search(query=query, search_type="all", limit=1000)
        else:
            media_records = self.media_repository.get_all(skip=0, limit=1000)
            document_records = self.document_repository.get_all(skip=0, limit=1000)
            results = [
                self._media_to_dict(item) | {"result_type": "media"}
                for item in media_records if item.is_active
            ]
            results.extend([
                self._document_to_dict(item) | {"result_type": "document"}
                for item in document_records if item.is_active
            ])
        results = self._filter_by_drive_access(results, user)
        return self._apply_filters(results, filters)

    @staticmethod
    def _apply_filters(records: List[Dict[str, Any]], filters: Dict[str, Any]):
        filtered = []
        for record in records:
            matches = True
            for field, expected in filters.items():
                if expected is None:
                    continue
                actual = record.get(field)
                if actual is None:
                    matches = False
                    break
                actual_text = " ".join(str(value) for value in actual) if isinstance(actual, list) else str(actual)
                if str(expected).lower() not in actual_text.lower():
                    matches = False
                    break
            if matches:
                filtered.append(record)
        return filtered

    @staticmethod
    def _media_to_dict(item):
        return {
            "id": item.id,
            "google_drive_file_id": item.google_drive_file_id,
            "title": item.title,
            "filename": item.filename,
            "description": item.description,
            "species": item.species,
            "location": item.location,
            "programme": item.programme,
            "photographer": item.photographer,
            "media_type": item.media_type,
            "tags": item.tags,
            "google_drive_url": item.google_drive_url,
            "usage_rights": item.usage_rights,
            "rights_notes": item.rights_notes,
            "verification_status": item.verification_status,
        }

    @staticmethod
    def _document_to_dict(item):
        return {
            "id": item.id,
            "google_drive_file_id": item.google_drive_file_id,
            "title": item.title,
            "description": item.description,
            "category": item.category,
            "programme": item.programme,
            "tags": item.tags,
            "extracted_text": item.extracted_text,
            "google_drive_url": item.google_drive_url,
            "is_verified": item.is_verified,
            "verification_status": item.verification_status,
        }
