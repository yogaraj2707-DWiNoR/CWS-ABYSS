"""Deterministic fact lookup over the user-approved CWS record corpus.

Only records whose ``source_document`` appears in the corpus manifest are
searchable. No language model or external knowledge is used to create facts.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse
from urllib.parse import urlparse


UNKNOWN_ANSWER = "I do not know"
DEFAULT_LIMIT = 20
MAX_LIMIT = 50

# Terms that describe the question rather than the wildlife record being asked
# about. Keep meaningful field names such as "scientific", "name", "GBIF" and
# "ID" so queries for record metadata remain searchable.
_STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being",
    "can", "could", "do", "does", "did", "for", "from", "give",
    "has", "have", "how", "i", "in", "is", "it", "its", "me",
    "of", "on", "or", "please", "show", "tell", "that", "the",
    "these", "this", "those", "to", "was", "were", "what", "when",
    "where", "which", "who", "why", "would", "should", "list",
    "find", "about", "species", "wildlife", "observation",
    "observations", "record", "records", "recorded", "found",
    "many", "number", "count", "total", "listed",
}

_SEARCH_FIELDS = (
    "record_id",
    "scientific_name",
    "common_name",
    "location",
    "observation_date",
    "habitat",
    "description",
    "document_type",
    "gbif_id",
    "source_document",
)


def _normalise_tokens(value: str) -> List[str]:
    return [
        token.casefold()
        for token in re.findall(r"[\w]+", value, flags=re.UNICODE)
        if len(token) > 1 and token.casefold() not in _STOP_WORDS
    ]


def _has_required_source_metadata(record: Dict[str, Any]) -> bool:
    """Require a real document date and original source-document URL.

    Observation dates and GBIF occurrence URLs are not substitutes for the
    date/link of the CWS source document itself.
    """
    document_date = record.get("document_date")
    original_link = record.get("original_link")
    if not isinstance(document_date, str) or not document_date.strip():
        return False
    if not isinstance(original_link, str) or not original_link.strip():
        return False
    parsed_link = urlparse(original_link.strip())
    return parsed_link.scheme in {"http", "https"} and bool(parsed_link.netloc)


def _has_required_source_metadata(record: Dict[str, Any]) -> bool:
    """Require a real document date and original source-document URL."""
    document_date = record.get("document_date")
    original_link = record.get("original_link")
    if not isinstance(document_date, str) or not document_date.strip():
        return False
    if not isinstance(original_link, str) or not original_link.strip():
        return False
    parsed_link = urlparse(original_link.strip())
    return parsed_link.scheme in {"http", "https"} and bool(parsed_link.netloc)


@lru_cache(maxsize=4)
def _load_corpus(path_string: str) -> Dict[str, Any]:
    path = Path(path_string)
    if not path.is_file():
        raise FileNotFoundError(
            f"Approved fact corpus was not found: {path}"
        )

    with path.open("r", encoding="utf-8") as corpus_file:
        corpus = json.load(corpus_file)

    if corpus.get("approval_status") != "APPROVED":
        raise ValueError("Fact lookup corpus is not marked APPROVED.")

    approved_documents = set(corpus.get("approved_documents") or [])
    safe_records = []
    for record in corpus.get("records") or []:
        if (
            isinstance(record, dict)
            and record.get("source_document") in approved_documents
            and record.get("record_id")
            and record.get("scientific_name")
            and record.get("location")
            and record.get("observation_date")
            and record.get("gbif_id")
            and _has_required_source_metadata(record)
            and _has_required_source_metadata(record)
        ):
            safe_records.append(record)

    return {
        "approved_documents": approved_documents,
        "records": safe_records,
    }


class ApprovedFactLookup:
    """Search approved wildlife records and return document-backed facts."""

    def __init__(self, corpus_path: Optional[Path] = None):
        if corpus_path is None:
            package_root = Path(__file__).resolve().parents[2]
            corpus_path = package_root / "data" / "approved_wildlife_records.json"
            # The repository currently keeps mirrored `backend/` and
            # `CWS_Backend_Package/` trees. Reuse the single canonical corpus
            # under backend/data when this module is imported from the mirror.
            shared_corpus = (
                package_root.parent
                / "backend"
                / "data"
                / "approved_wildlife_records.json"
            )
            if not corpus_path.is_file() and shared_corpus.is_file():
                corpus_path = shared_corpus
        self.corpus_path = Path(corpus_path).resolve()
        self._corpus = _load_corpus(str(self.corpus_path))

    def _find_matches(self, query: str) -> List[Dict[str, Any]]:
        query = (query or "").strip()
        if not query:
            raise ValueError("Question cannot be empty.")

        terms = list(dict.fromkeys(_normalise_tokens(query)))
        if not terms:
            return []

        matches = []
        for record in self._corpus["records"]:
            searchable_text = " ".join(
                f"{field.replace('_', ' ')} {record.get(field) or ''}"
                for field in _SEARCH_FIELDS
            ).casefold()
            if all(term in searchable_text for term in terms):
                # Prefer exact ID and scientific-name hits over incidental
                # matches in descriptive metadata.
                score = sum(
                    3 if term in str(record.get("record_id", "")).casefold()
                    else 2 if term in str(record.get("scientific_name", "")).casefold()
                    else 1
                    for term in terms
                )
                matches.append((score, record))

        matches.sort(
            key=lambda item: (-item[0], item[1]["record_id"])
        )
        return [record for _, record in matches]

    def search_records(self, query: str, limit: int = DEFAULT_LIMIT) -> List[Dict[str, Any]]:
        """Return only approved records matching every meaningful query term."""
        try:
            result_limit = max(1, min(int(limit), MAX_LIMIT))
        except (TypeError, ValueError):
            result_limit = DEFAULT_LIMIT
        return self._find_matches(query)[:result_limit]

    @staticmethod
    def _fact_for_record(record: Dict[str, Any]) -> Dict[str, Any]:
        record_id = record["record_id"]
        scientific_name = record["scientific_name"]
        location = record["location"]
        observation_date = record["observation_date"]
        gbif_id = record["gbif_id"]
        source_document = record["source_document"]
        document_date = record["document_date"].strip()
        original_link = record["original_link"].strip()

        common_name = record.get("common_name")
        heading_evidence = f"{common_name}; " if common_name else ""
        fact_name = (
            f"{common_name} ({scientific_name})"
            if common_name else scientific_name
        )
        evidence = (
            heading_evidence
            + f"Record ID: {record_id}; "
            f"Scientific Name: {scientific_name}; "
            f"Location: {location}; "
            f"Observation Date: {observation_date}; "
            f"GBIF ID: {gbif_id}"
        )
        return {
            "fact": (
                f"Record {record_id} lists {fact_name} at {location} "
                f"on {observation_date}."
            ),
            "evidence": evidence,
            "source": {
                "document_name": source_document,
                "document_date": document_date,
                "original_link": original_link,
                # Keep the legacy source_link field, but point it to the
                # original CWS document rather than the GBIF occurrence page.
                "source_link": original_link,
                "record_id": record_id,
                "observation_date": observation_date,
                "gbif_id": gbif_id,
                "gbif_link": record.get("source_link"),
                "approval_status": "APPROVED",
            },
            "evidence_status": "APPROVED_DOCUMENT_MATCH",
        }

    def answer_question(self, question: str, limit: int = DEFAULT_LIMIT) -> Dict[str, Any]:
        """Answer using approved records only; otherwise return the exact fallback."""
        matches = self._find_matches(question)
        if not matches:
            return {
                "answer": UNKNOWN_ANSWER,
                "facts": [],
                "sources": [],
                "result_count": 0,
                "total_matches": 0,
                "has_more": False,
                "verification_status": "NO_EVIDENCE",
            }

        try:
            result_limit = max(1, min(int(limit), MAX_LIMIT))
        except (TypeError, ValueError):
            result_limit = DEFAULT_LIMIT
        records = matches[:result_limit]
        facts = [self._fact_for_record(record) for record in records]
        sources = []
        seen_sources = set()
        for fact in facts:
            source = fact["source"]
            key = (source["document_name"], source["record_id"])
            if key not in seen_sources:
                sources.append(source)
                seen_sources.add(key)

        returned_count = len(facts)
        total_matches = len(matches)
        if returned_count < total_matches:
            answer = (
                f"Showing {returned_count} of {total_matches} matching records "
                "in the approved documents."
            )
        else:
            noun = "record" if total_matches == 1 else "records"
            answer = (
                f"Found {total_matches} matching {noun} "
                "in the approved documents."
            )
        return {
            "answer": answer,
            "facts": facts,
            "sources": sources,
            "result_count": returned_count,
            "total_matches": total_matches,
            "has_more": returned_count < total_matches,
            "verification_status": "APPROVED_DOCUMENT_MATCH",
        }
