"""
CWS Media & Information Hub
File: image_metadata.py

Extracts technical metadata from wildlife images.
"""

import logging

from pathlib import Path
from datetime import datetime
from PIL import Image, ExifTags, UnidentifiedImageError


logger = logging.getLogger(__name__)


class ImageMetadataError(Exception):
    """Raised when image metadata extraction fails."""
    pass


class ImageMetadataExtractor:
    """Extracts metadata from image files."""

    # -----------------------------------------
    # INITIALISATION
    # -----------------------------------------

    def __init__(self):

        self.supported_formats = {
            "JPEG",
            "PNG",
            "WEBP",
            "TIFF",
            "BMP"
        }

    # -----------------------------------------
    # FILE SIZE
    # -----------------------------------------

    @staticmethod
    def get_file_size(file_path: Path) -> int:

        return file_path.stat().st_size

    # -----------------------------------------
    # EXIF EXTRACTION
    # -----------------------------------------

    @staticmethod
    def extract_exif(image: Image.Image) -> dict:

        exif_data = {}

        try:

            exif = image.getexif()

            if not exif:
                return exif_data

            exif_names = {
                value: key
                for key, value in ExifTags.TAGS.items()
            }

            relevant_fields = [
                "Make",
                "Model",
                "DateTime",
                "DateTimeOriginal",
                "Orientation",
                "LensModel"
            ]

            for field in relevant_fields:

                tag_id = exif_names.get(field)

                if tag_id is None:
                    continue

                value = exif.get(tag_id)

                if value is not None:

                    exif_data[field] = str(value)

        except Exception:

            logger.warning(
                "Unable to extract image EXIF information."
            )

        return exif_data

    # -----------------------------------------
    # DATE NORMALISATION
    # -----------------------------------------

    @staticmethod
    def normalise_date(exif_data: dict):

        date_value = (
            exif_data.get("DateTimeOriginal")
            or exif_data.get("DateTime")
        )

        if not date_value:
            return None

        for date_format in (
            "%Y:%m:%d %H:%M:%S",
            "%Y-%m-%d %H:%M:%S"
        ):

            try:

                return datetime.strptime(
                    date_value,
                    date_format
                ).isoformat()

            except ValueError:
                continue

        return None

    # -----------------------------------------
    # EXTRACT IMAGE METADATA
    # -----------------------------------------

    def extract(self, file_path: str) -> dict:

        path = Path(file_path)

        if not path.exists():

            raise ImageMetadataError(
                "Image file does not exist."
            )

        try:

            with Image.open(path) as image:

                image_format = image.format

                if image_format not in self.supported_formats:

                    raise ImageMetadataError(
                        "Unsupported image format."
                    )

                exif_data = self.extract_exif(image)

                metadata = {

                    "filename": path.name,

                    "extension": path.suffix.lower(),

                    "format": image_format,

                    "width": image.width,

                    "height": image.height,

                    "aspect_ratio": round(
                        image.width / image.height,
                        3
                    ) if image.height else None,

                    "mode": image.mode,

                    "file_size_bytes": self.get_file_size(path),

                    "camera_make": exif_data.get("Make"),

                    "camera_model": exif_data.get("Model"),

                    "lens_model": exif_data.get("LensModel"),

                    "orientation": exif_data.get("Orientation"),

                    "captured_at": self.normalise_date(exif_data),

                    "metadata_extracted_at": datetime.now().isoformat()

                }

                return metadata

        except UnidentifiedImageError:

            raise ImageMetadataError(
                "The file is not a valid image."
            )

        except ImageMetadataError:
            raise

        except Exception as error:

            logger.exception(
                "Image metadata extraction failed."
            )

            raise ImageMetadataError(
                "Unable to extract image metadata."
            ) from error


def extract_image_metadata(file_path: str) -> dict:

    extractor = ImageMetadataExtractor()

    return extractor.extract(file_path)