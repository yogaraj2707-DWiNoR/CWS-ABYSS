"""
Semantic search utilities.

Uses sentence-transformers to compare query embeddings
with previously generated record embeddings.

Embeddings should be generated during indexing and stored
alongside the corresponding database records.
"""

from typing import Any, Dict, Iterable, List, Optional

import numpy as np


class SemanticSearch:
    """Performs similarity-based semantic searching."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):

        self.model_name = model_name
        self.model = None

    def load_model(self):
        """Load the embedding model when required."""

        if self.model is not None:
            return

        try:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(self.model_name)

        except ImportError as exc:
            raise RuntimeError(
                "sentence-transformers is not installed. "
                "Install it using: pip install sentence-transformers"
            ) from exc

    def generate_embedding(self, text: str) -> List[float]:
        """Generate an embedding for a text string."""

        if not text or not text.strip():
            raise ValueError("Text cannot be empty.")

        self.load_model()

        embedding = self.model.encode(
            text,
            normalize_embeddings=True,
        )

        return embedding.tolist()

    def search(
        self,
        query: str,
        records: Iterable[Dict[str, Any]],
        embedding_field: str = "embedding",
        threshold: float = 0.35,
        limit: int = 20,
    ) -> List[Dict[str, Any]]:
        """
        Search records using cosine similarity.

        Each record must contain a previously generated
        embedding in the specified embedding field.
        """

        if not query or not query.strip():
            return []

        self.load_model()

        query_embedding = np.array(
            self.generate_embedding(query),
            dtype=np.float32,
        )

        results = []

        for record in records:

            stored_embedding = record.get(embedding_field)

            if not stored_embedding:
                continue

            try:
                record_embedding = np.array(
                    stored_embedding,
                    dtype=np.float32,
                )

                if record_embedding.shape != query_embedding.shape:
                    continue

                denominator = (
                    np.linalg.norm(query_embedding)
                    * np.linalg.norm(record_embedding)
                )

                if denominator == 0:
                    continue

                similarity = float(
                    np.dot(query_embedding, record_embedding)
                    / denominator
                )

                if similarity >= threshold:

                    result = dict(record)
                    result["_semantic_score"] = similarity

                    results.append(result)

            except (TypeError, ValueError):
                continue

        results.sort(
            key=lambda item: item["_semantic_score"],
            reverse=True,
        )

        return results[:limit]


def search_semantic(
    query: str,
    records: Iterable[Dict[str, Any]],
    threshold: float = 0.35,
    limit: int = 20,
) -> List[Dict[str, Any]]:
    """Convenience function for semantic searching."""

    engine = SemanticSearch()

    return engine.search(
        query=query,
        records=records,
        threshold=threshold,
        limit=limit,
    )