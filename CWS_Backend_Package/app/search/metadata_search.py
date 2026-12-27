"""
Metadata-based search utilities.

Supports filtering media and document records using
structured metadata.
"""

from typing import Any, Dict, Iterable, List, Optional


class MetadataSearch:
    """Searches records using metadata filters."""

    def search(
        self,
        records: Iterable[Dict[str, Any]],
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Filter records using metadata.

        Supported filters can include:
        - species
        - location
        - photographer
        - programme
        - file_type
        - media_type
        - date_from
        - date_to
        """

        if not filters:
            return list(records)

        results = []

        for record in records:
            if self._matches_filters(record, filters):
                results.append(dict(record))

        return results

    def _matches_filters(
        self,
        record: Dict[str, Any],
        filters: Dict[str, Any],
    ) -> bool:

        for field, expected_value in filters.items():

            if expected_value is None or expected_value == "":
                continue

            actual_value = record.get(field)

            if actual_value is None:
                return False

            if field in ["date_from", "date_to"]:
                continue

            if isinstance(actual_value, list):
                actual_values = [
                    str(value).lower()
                    for value in actual_value
                ]

                if str(expected_value).lower() not in actual_values:
                    return False

            elif isinstance(actual_value, str):
                if str(expected_value).lower() not in actual_value.lower():
                    return False

            else:
                if actual_value != expected_value:
                    return False

        return self._matches_date_filters(record, filters)

    def _matches_date_filters(
        self,
        record: Dict[str, Any],
        filters: Dict[str, Any],
    ) -> bool:

        date_value = record.get("created_at") or record.get("capture_date")

        date_from = filters.get("date_from")
        date_to = filters.get("date_to")

        if not date_from and not date_to:
            return True

        if not date_value:
            return False

        date_value = str(date_value)[:10]

        if date_from:
            if date_value < str(date_from)[:10]:
                return False

        if date_to:
            if date_value > str(date_to)[:10]:
                return False

        return True


def search_metadata(
    records: Iterable[Dict[str, Any]],
    filters: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """Convenience function for metadata searching."""

    engine = MetadataSearch()

    return engine.search(
        records=records,
        filters=filters,
    )