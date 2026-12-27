"""
Search result ranking utilities.

Combines keyword, metadata, document,
and semantic relevance scores.
"""

from typing import Any, Dict, Iterable, List


class SearchRanking:
    """Ranks search results using weighted relevance scores."""

    DEFAULT_WEIGHTS = {
        "keyword": 0.30,
        "metadata": 0.20,
        "document": 0.20,
        "semantic": 0.30,
    }

    def __init__(self, weights=None):

        self.weights = weights or self.DEFAULT_WEIGHTS.copy()

    def rank(
        self,
        records: Iterable[Dict[str, Any]],
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Calculate combined scores and rank records.

        Expected optional score fields:
        - _keyword_score
        - _metadata_score
        - _document_score
        - _semantic_score
        """

        records = list(records)

        if not records:
            return []

        keyword_scores = [
            float(record.get("_keyword_score", 0))
            for record in records
        ]

        metadata_scores = [
            float(record.get("_metadata_score", 0))
            for record in records
        ]

        document_scores = [
            float(record.get("_document_score", 0))
            for record in records
        ]

        semantic_scores = [
            float(record.get("_semantic_score", 0))
            for record in records
        ]

        max_keyword = max(keyword_scores, default=0)
        max_metadata = max(metadata_scores, default=0)
        max_document = max(document_scores, default=0)

        results = []

        for record in records:

            keyword = self._normalise(
                record.get("_keyword_score", 0),
                max_keyword,
            )

            metadata = self._normalise(
                record.get("_metadata_score", 0),
                max_metadata,
            )

            document = self._normalise(
                record.get("_document_score", 0),
                max_document,
            )

            semantic = max(
                0,
                min(
                    1,
                    float(record.get("_semantic_score", 0)),
                ),
            )

            combined_score = (
                keyword * self.weights["keyword"]
                + metadata * self.weights["metadata"]
                + document * self.weights["document"]
                + semantic * self.weights["semantic"]
            )

            result = dict(record)

            result["_combined_score"] = round(
                combined_score,
                4,
            )

            results.append(result)

        results.sort(
            key=lambda item: item["_combined_score"],
            reverse=True,
        )

        return results[:limit]

    @staticmethod
    def _normalise(value: Any, maximum: float) -> float:

        if maximum <= 0:
            return 0.0

        return min(
            1.0,
            max(0.0, float(value) / maximum),
        )


def rank_search_results(
    records: Iterable[Dict[str, Any]],
    limit: int = 50,
) -> List[Dict[str, Any]]:
    """Convenience function for ranking search results."""

    engine = SearchRanking()

    return engine.rank(
        records=records,
        limit=limit,
    )