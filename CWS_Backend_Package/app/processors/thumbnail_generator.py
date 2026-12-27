"""
CWS Media & Information Hub
File: thumbnail_generator.py

Generates image and video thumbnails.
"""

import logging
import subprocess

from pathlib import Path
from PIL import Image, ImageOps


logger = logging.getLogger(__name__)


class ThumbnailGenerationError(Exception):
    """Raised when thumbnail generation fails."""
    pass


class ThumbnailGenerator:
    """Generates thumbnails for media files."""

    # -----------------------------------------
    # INITIALISATION
    # -----------------------------------------

    def __init__(
        self,
        width: int = 400,
        height: int = 300,
        ffmpeg_path: str = "ffmpeg"
    ):

        self.width = width

        self.height = height

        self.ffmpeg_path = ffmpeg_path

    # -----------------------------------------
    # CREATE OUTPUT DIRECTORY
    # -----------------------------------------

    @staticmethod
    def prepare_output_directory(
        output_directory: str
    ) -> Path:

        directory = Path(
            output_directory
        ).resolve()

        directory.mkdir(
            parents=True,
            exist_ok=True
        )

        return directory

    # -----------------------------------------
    # GENERATE IMAGE THUMBNAIL
    # -----------------------------------------

    def generate_image_thumbnail(
        self,
        image_path: str,
        output_directory: str,
        output_filename: str
    ) -> str:

        source = Path(image_path)

        if not source.exists():

            raise ThumbnailGenerationError(
                "Source image does not exist."
            )

        output_dir = self.prepare_output_directory(
            output_directory
        )

        output_name = Path(
            output_filename
        ).stem + ".jpg"

        output_path = (
            output_dir / output_name
        ).resolve()

        if output_dir not in output_path.parents:

            raise ThumbnailGenerationError(
                "Invalid thumbnail output path."
            )

        try:

            with Image.open(source) as image:

                image = ImageOps.exif_transpose(image)

                image = image.convert("RGB")

                image.thumbnail(
                    (self.width, self.height),
                    Image.Resampling.LANCZOS
                )

                background = Image.new(
                    "RGB",
                    (self.width, self.height),
                    (245, 245, 245)
                )

                x_position = (
                    self.width - image.width
                ) // 2

                y_position = (
                    self.height - image.height
                ) // 2

                background.paste(
                    image,
                    (x_position, y_position)
                )

                background.save(
                    output_path,
                    format="JPEG",
                    quality=85,
                    optimize=True
                )

            logger.info(
                "Image thumbnail generated: %s",
                output_path.name
            )

            return str(output_path)

        except Exception as error:

            logger.exception(
                "Image thumbnail generation failed."
            )

            raise ThumbnailGenerationError(
                "Unable to generate image thumbnail."
            ) from error

    # -----------------------------------------
    # GENERATE VIDEO THUMBNAIL
    # -----------------------------------------

    def generate_video_thumbnail(
        self,
        video_path: str,
        output_directory: str,
        output_filename: str,
        timestamp: str = "00:00:01"
    ) -> str:

        source = Path(video_path)

        if not source.exists():

            raise ThumbnailGenerationError(
                "Source video does not exist."
            )

        output_dir = self.prepare_output_directory(
            output_directory
        )

        output_name = Path(
            output_filename
        ).stem + ".jpg"

        output_path = (
            output_dir / output_name
        ).resolve()

        if output_dir not in output_path.parents:

            raise ThumbnailGenerationError(
                "Invalid thumbnail output path."
            )

        command = [

            self.ffmpeg_path,

            "-y",

            "-ss",
            timestamp,

            "-i",
            str(source),

            "-frames:v",
            "1",

            "-vf",
            f"scale={self.width}:{self.height}:force_original_aspect_ratio=decrease,"
            f"pad={self.width}:{self.height}:(ow-iw)/2:(oh-ih)/2",

            "-q:v",
            "3",

            str(output_path)

        ]

        try:

            subprocess.run(

                command,

                capture_output=True,

                text=True,

                check=True,

                timeout=120

            )

            if not output_path.exists():

                raise ThumbnailGenerationError(
                    "FFmpeg did not generate a thumbnail."
                )

            logger.info(
                "Video thumbnail generated: %s",
                output_path.name
            )

            return str(output_path)

        except FileNotFoundError:

            raise ThumbnailGenerationError(
                "FFmpeg was not found. Install FFmpeg and configure PATH."
            )

        except subprocess.TimeoutExpired:

            raise ThumbnailGenerationError(
                "Video thumbnail generation timed out."
            )

        except subprocess.CalledProcessError:

            logger.exception(
                "FFmpeg failed to generate video thumbnail."
            )

            raise ThumbnailGenerationError(
                "Unable to generate video thumbnail."
            )

    # -----------------------------------------
    # AUTOMATIC THUMBNAIL GENERATION
    # -----------------------------------------

    def generate_thumbnail(
        self,
        file_path: str,
        output_directory: str,
        output_filename: str
    ) -> str:

        extension = Path(
            file_path
        ).suffix.lower()

        image_extensions = {
            ".jpg",
            ".jpeg",
            ".png",
            ".webp",
            ".tiff",
            ".bmp"
        }

        video_extensions = {
            ".mp4",
            ".mov",
            ".avi",
            ".mkv",
            ".webm",
            ".m4v"
        }

        if extension in image_extensions:

            return self.generate_image_thumbnail(

                file_path,

                output_directory,

                output_filename

            )

        if extension in video_extensions:

            return self.generate_video_thumbnail(

                file_path,

                output_directory,

                output_filename

            )

        raise ThumbnailGenerationError(
            "Unsupported media format for thumbnail generation."
        )


def get_thumbnail_generator():

    return ThumbnailGenerator()