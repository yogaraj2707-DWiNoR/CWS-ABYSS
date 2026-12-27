"""
CWS Media & Information Hub
File: image_description.py

Generates AI-assisted descriptions of wildlife photographs.
"""

import base64
import logging
import mimetypes
from pathlib import Path
from typing import Optional

from openai import OpenAI

from app.ai.ai_service import get_ai_service


logger = logging.getLogger(__name__)


class ImageDescriptionError(Exception):
    """Raised when image description processing fails."""
    pass


class ImageDescriptionService:
    """AI-assisted wildlife image description service."""

    ALLOWED_EXTENSIONS = {
        ".jpg",
        ".jpeg",
        ".png",
        ".webp"
    }

    def __init__(self):

        self.ai_service = get_ai_service()

        self.client = self.ai_service.client

        self.model = self.ai_service.model

    def describe_image(
        self,
        image_path: str,
        additional_context: Optional[str] = None
    ) -> dict:

        path = Path(image_path)

        if not path.exists():
            raise ImageDescriptionError(
                "Image file does not exist."
            )

        if path.suffix.lower() not in self.ALLOWED_EXTENSIONS:
            raise ImageDescriptionError(
                "Unsupported image format."
            )

        mime_type, _ = mimetypes.guess_type(str(path))

        if not mime_type or not mime_type.startswith("image/"):
            raise ImageDescriptionError(
                "Invalid image format."
            )

        try:

            with open(path, "rb") as image_file:

                encoded_image = base64.b64encode(
                    image_file.read()
                ).decode("utf-8")

            prompt = """
            Describe this wildlife photograph for an internal
            wildlife research and conservation media archive.

            Return JSON with these fields:

            {
                "description": "A concise visual description",
                "visible_subjects": [],
                "possible_species": [],
                "visible_environment": "",
                "visible_activity": "",
                "keywords": [],
                "uncertainties": []
            }

            Rules:

            1. Only describe what is visually supported.
            2. Do not invent the location or date.
            3. Do not invent the photographer.
            4. Do not claim a species identification is certain
               when the image is ambiguous.
            5. Clearly mention uncertainty.
            6. Do not infer conservation statistics.
            """

            if additional_context:

                prompt += (
                    "\nAdditional context supplied by the user:\n"
                    + additional_context
                )

            response = self.client.chat.completions.create(

                model=self.model,

                messages=[
                    {
                        "role": "user",

                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": (
                                        f"data:{mime_type};base64,"
                                        f"{encoded_image}"
                                    )
                                }
                            }
                        ]
                    }
                ],

                response_format={
                    "type": "json_object"
                },

                temperature=0.1

            )

            result = response.choices[0].message.content

            import json

            description = json.loads(result)

            return {
                "success": True,
                "description": description,
                "source": "AI_GENERATED",
                "verification_status": "PENDING_REVIEW"
            }

        except ImageDescriptionError:
            raise

        except Exception:

            logger.exception(
                "Wildlife image description failed"
            )

            raise ImageDescriptionError(
                "Unable to generate image description."
            )


def get_image_description_service():

    return ImageDescriptionService()