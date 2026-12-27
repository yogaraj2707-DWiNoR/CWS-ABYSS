"""
Keyword-based search utilities.

Provides basic keyword matching across filenames, descriptions,
tags, and extracted document text.
"""

import re
from typing import Any, Dict, Iterable, List, Optional


class KeywordSearch:
    """Performs simple keyword-based searches."""

    def tokenize(self, text: str) -> List[str]:
        """Convert text into lowercase searchable tokens."""
        if not text:
            return []

        return re.findall(r"\b[\w-]+\b", text.lower())

    def search(
        self,
        query: str,
        records: Iterable[Dict[str, Any]],
        fields: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search records using keyword matching.

        Args:
            query: User's search query.
            records: Records to search.
            fields: Fields to search in each record.

        Returns:
            Matching records with keyword relevance scores.
        """

        if not query or not query.strip():
            return []

        if fields is None:
            fields = [
                "name",
                "filename",
                "title",
                "description",
                "tags",
                "extracted_text",
            ]

        query_tokens = set(self.tokenize(query))

        if not query_tokens:
            return []

        results = []

        for record in records:
            score = 0
            matched_tokens = set()

            for field in fields:
                value = record.get(field)

                if value is None:
                    continue

                if isinstance(value, list):
                    text = " ".join(str(item) for item in value)
                else:
                    text = str(value)

                field_tokens = set(self.tokenize(text))
                matches = query_tokens.intersection(field_tokens)

                if matches:
                    matched_tokens.update(matches)

                    # Give stronger weight to title and filename matches.
                    if field in ["name", "filename", "title"]:
                        score += len(matches) * 3
                    elif field == "tags":
                        score += len(matches) * 2
                    else:
                        score += len(matches)

            if score > 0:
                result = dict(record)
                result["_keyword_score"] = score
                result["_matched_keywords"] = sorted(matched_tokens)
                results.append(result)

        results.sort(
            key=lambda item: item["_keyword_score"],
            reverse=True,
        )

        return results


def search_keywords(
    query: str,
    records: Iterable[Dict[str, Any]],
    fields: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """Convenience function for keyword searching."""

    engine = KeywordSearch()

    return engine.search(
        query=query,
        records=records,
        fields=fields,
    )