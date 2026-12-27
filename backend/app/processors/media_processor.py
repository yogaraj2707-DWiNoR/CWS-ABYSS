"""
CWS Media & Information Hub
File: media_processor.py

Coordinates wildlife image and video processing.
"""

import logging

from pathlib import Path
from datetime import datetime

from app.processors.image_metadata import (
    ImageMetadataExtractor
)

from app.processors.video_metadata import (
    VideoMetadataExtractor
)

from app.processors.thumbnail_generator import (
    ThumbnailGenerator
)


logger = logging.getLogger(__name__)


class MediaProcessingError(Exception):
    """Raised when media processing fails."""
    pass


class MediaProcessor:
    """Processes wildlife images and videos."""

    IMAGE_EXTENSIONS = {

        ".jpg",
        ".jpeg",
        ".png",
        ".webp",
        ".tiff",
        ".bmp"

    }

    VIDEO_EXTENSIONS = {

        ".mp4",
        ".mov",
        ".avi",
        ".mkv",
        ".webm",
        ".m4v"

    }

    # -----------------------------------------
    # INITIALISATION
    # -----------------------------------------

    def __init__(self):

        self.image_extractor = ImageMetadataExtractor()

        self.video_extractor = VideoMetadataExtractor()

        self.thumbnail_generator = ThumbnailGenerator()

    # -----------------------------------------
    # PROCESS IMAGE
    # -----------------------------------------

    def process_image(
        self,
        file_path: str,
        thumbnail_directory: str
    ) -> dict:

        path = Path(file_path)

        metadata = self.image_extractor.extract(
            str(path)
        )

        thumbnail_path = (
            self.thumbnail_generator.generate_image_thumbnail(

                image_path=str(path),

                output_directory=thumbnail_directory,

                output_filename=path.name

            )
        )

        return {

            "success": True,

            "media_type": "image",

            "metadata": metadata,

            "thumbnail_path": thumbnail_path,

            "processed_at": datetime.now().isoformat()

        }

    # -----------------------------------------
    # PROCESS VIDEO
    # -----------------------------------------

    def process_video(
        self,
        file_path: str,
        thumbnail_directory: str
    ) -> dict:

        path = Path(file_path)

        metadata = self.video_extractor.extract(
            str(path)
        )

        thumbnail_path = (
            self.thumbnail_generator.generate_video_thumbnail(

                video_path=str(path),

                output_directory=thumbnail_directory,

                output_filename=path.name

            )
        )

        return {

            "success": True,

            "media_type": "video",

            "metadata": metadata,

            "thumbnail_path": thumbnail_path,

            "processed_at": datetime.now().isoformat()

        }

    # -----------------------------------------
    # AUTOMATIC MEDIA PROCESSING
    # -----------------------------------------

    def process(
        self,
        file_path: str,
        thumbnail_directory: str
    ) -> dict:

        path = Path(file_path)

        if not path.exists():

            raise MediaProcessingError(
                "Media file does not exist."
            )

        extension = path.suffix.lower()

        try:

            if extension in self.IMAGE_EXTENSIONS:

                result = self.process_image(

                    file_path=str(path),

                    thumbnail_directory=thumbnail_directory

                )

            elif extension in self.VIDEO_EXTENSIONS:

                result = self.process_video(

                    file_path=str(path),

                    thumbnail_directory=thumbnail_directory

                )

            else:

                raise MediaProcessingError(
                    "Unsupported media format."
                )

            logger.info(
                "Media processing completed: %s",
                path.name
            )

            return result

        except MediaProcessingError:
            raise

        except Exception as error:

            logger.exception(
                "Media processing failed: %s",
                path.name
            )

            raise MediaProcessingError(
                "Unable to process media file."
            ) from error


def process_media(
    file_path: str,
    thumbnail_directory: str
) -> dict:

    processor = MediaProcessor()

    return processor.process(

        file_path=file_path,

        thumbnail_directory=thumbnail_directory

    )