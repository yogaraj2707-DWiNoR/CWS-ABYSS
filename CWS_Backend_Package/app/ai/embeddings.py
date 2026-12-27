"""
CWS Media & Information Hub
File: embeddings.py

Creates text embeddings for semantic search.
"""

import logging
import os
from typing import List

from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()

logger = logging.getLogger(__name__)


class EmbeddingError(Exception):
    """Raised when embedding generation fails."""
    pass


class EmbeddingService:
    """Generates embeddings for CWS search."""

    def __init__(self):

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:

            raise EmbeddingError(
                "OPENAI_API_KEY is missing."
            )

        self.client = OpenAI(
            api_key=api_key
        )

        self.model = os.getenv(
            "OPENAI_EMBEDDING_MODEL",
            "text-embedding-3-small"
        )

    def generate_embedding(
        self,
        text: str
    ) -> List[float]:

        if not text or not text.strip():

            raise EmbeddingError(
                "Cannot generate embedding for empty text."
            )

        try:

            response = self.client.embeddings.create(

                model=self.model,

                input=text.strip()

            )

            return response.data[0].embedding

        except Exception:

            logger.exception(
                "Embedding generation failed"
            )

            raise EmbeddingError(
                "Unable to generate text embedding."
            )

    def generate_batch_embeddings(
        self,
        texts: List[str]
    ) -> List[List[float]]:

        if not texts:

            return []

        cleaned_texts = [
            text.strip()
            for text in texts
        ]

        if any(not text for text in cleaned_texts):

            raise EmbeddingError(
                "Batch contains empty text."
            )

        try:

            response = self.client.embeddings.create(

                model=self.model,

                input=cleaned_texts

            )

            sorted_data = sorted(
                response.data,
                key=lambda item: item.index
            )

            return [
                item.embedding
                for item in sorted_data
            ]

        except Exception:

            logger.exception(
                "Batch embedding generation failed"
            )

            raise EmbeddingError(
                "Unable to generate batch embeddings."
            )


def get_embedding_service():

    return EmbeddingService()