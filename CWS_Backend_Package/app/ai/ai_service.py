"""
CWS Media & Information Hub
File: ai_service.py

Central service for communicating with the AI provider.
"""

import logging
from functools import lru_cache
from typing import Optional

from openai import OpenAI
from pydantic import BaseModel
from dotenv import load_dotenv
import os


load_dotenv()

logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    """Raised when an AI operation fails."""
    pass


class AIResponse(BaseModel):
    """Standard response returned by the AI service."""

    success: bool
    content: Optional[str] = None
    error: Optional[str] = None


class AIService:
    """Central AI service for the CWS application."""

    def __init__(self):

        self.api_key = os.getenv("OPENAI_API_KEY")

        self.model = os.getenv(
            "OPENAI_MODEL",
            "gpt-4o-mini"
        )

        if not self.api_key:
            raise AIServiceError(
                "OPENAI_API_KEY is missing from environment variables."
            )

        self.client = OpenAI(
            api_key=self.api_key
        )

    def generate_response(
        self,
        prompt: str,
        system_instruction: str = (
            "You are an AI assistant supporting the "
            "Centre for Wildlife Studies."
        ),
        temperature: float = 0.2
    ) -> AIResponse:

        try:

            response = self.client.chat.completions.create(

                model=self.model,

                messages=[
                    {
                        "role": "system",
                        "content": system_instruction
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                temperature=temperature

            )

            content = response.choices[0].message.content

            return AIResponse(
                success=True,
                content=content
            )

        except Exception as error:

            logger.exception("AI response generation failed")

            return AIResponse(
                success=False,
                error="AI service request failed."
            )

    def generate_json_response(
        self,
        prompt: str,
        system_instruction: str
    ) -> AIResponse:

        try:

            response = self.client.chat.completions.create(

                model=self.model,

                messages=[
                    {
                        "role": "system",
                        "content": system_instruction
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                response_format={
                    "type": "json_object"
                },

                temperature=0.1

            )

            content = response.choices[0].message.content

            return AIResponse(
                success=True,
                content=content
            )

        except Exception:

            logger.exception("AI JSON generation failed")

            return AIResponse(
                success=False,
                error="AI JSON generation failed."
            )


@lru_cache(maxsize=1)
def get_ai_service() -> AIService:
    """
    Returns a shared AI service instance.
    """

    return AIService()