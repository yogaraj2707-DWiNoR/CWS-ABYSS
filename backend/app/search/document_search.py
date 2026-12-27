
"""
Document search utilities.

Searches extracted text and metadata from indexed documents.
"""

import re
from typing import Any, Dict, Iterable, List


class DocumentSearch:
    """Searches indexed document content and metadata."""

    def search(
        self,
        query: str,
        documents: Iterable[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        if not query or not query.strip():
            return []

        query = query.lower().strip()
        query_words = set(re.findall(r"\b[\w-]+\b", query))

        if not query_words:
            return []

        results = []

        for document in documents:

            title = str(document.get("title") or "")
            description = str(document.get("description") or "")
            tags = document.get("tags") or []
            extracted_text = str(document.get("extracted_text") or "")

            if not isinstance(tags, list):
                tags = [tags]

            title_lower = title.lower()
            description_lower = description.lower()
            text_lower = extracted_text.lower()
            tags_text = " ".join(str(tag) for tag in tags).lower()

            combined_text = " ".join([
                title_lower,
                description_lower,
                tags_text,
                text_lower,
            ])

            matched_words = query_words.intersection(
                set(re.findall(r"\b[\w-]+\b", combined_text))
            )

            if not matched_words:
                continue

            score = self._calculate_score(
                query=query,
                query_words=query_words,
                title=title_lower,
                description=description_lower,
                tags=tags_text,
                text=text_lower,
            )

            snippets = self._extract_snippets(
                text=extracted_text,
                query_words=query_words,
            )

            result = dict(document)
            result["_document_score"] = score
            result["_snippets"] = snippets

            results.append(result)

        results.sort(
            key=lambda item: item["_document_score"],
            reverse=True,
        )

        return results

    def _calculate_score(
        self,
        query: str,
        query_words: set,
        title: str,
        description: str,
        tags: str,
        text: str,
    ) -> int:

        score = 0

        if query in title:
            score += 20

        if query in description:
            score += 10

        if query in tags:
            score += 10

        if query in text:
            score += 5

        for word in query_words:

            pattern = rf"\b{re.escape(word)}\b"

            score += len(re.findall(pattern, title)) * 5
            score += len(re.findall(pattern, description)) * 3
            score += len(re.findall(pattern, tags)) * 3
            score += len(re.findall(pattern, text))

        return score

    def _extract_snippets(
        self,
        text: str,
        query_words: set,
        snippet_length: int = 250,
        max_snippets: int = 3,
    ) -> List[str]:

        if not text:
            return []

        snippets = []
        text_lower = text.lower()

        for word in query_words:

            match = re.search(
                rf"\b{re.escape(word)}\b",
                text_lower,
            )

            if not match:
                continue

            position = match.start()

            start = max(0, position - snippet_length // 2)
            end = min(
                len(text),
                position + snippet_length // 2,
            )

            snippet = text[start:end].strip()

            if start > 0:
                snippet = "..." + snippet

            if end < len(text):
                snippet += "..."

            if snippet not in snippets:
                snippets.append(snippet)

            if len(snippets) >= max_snippets:
                break

        return snippets


def search_documents(
    query: str,
    documents: Iterable[Dict[str, Any]],
) -> List[Dict[str, Any]]:

    engine = DocumentSearch()

    return engine.search(
        query=query,
        documents=documents,
    )
