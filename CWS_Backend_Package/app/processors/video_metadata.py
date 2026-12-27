"""
CWS Media & Information Hub
File: video_metadata.py

Extracts technical metadata from wildlife videos.
"""

import json
import logging
import subprocess

from pathlib import Path
from datetime import datetime


logger = logging.getLogger(__name__)


class VideoMetadataError(Exception):
    """Raised when video metadata extraction fails."""
    pass


class VideoMetadataExtractor:
    """Extracts metadata from video files."""

    SUPPORTED_EXTENSIONS = {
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

    def __init__(self, ffprobe_path="ffprobe"):

        self.ffprobe_path = ffprobe_path

    # -----------------------------------------
    # FRAME RATE CONVERSION
    # -----------------------------------------

    @staticmethod
    def parse_frame_rate(value):

        if not value or value == "0/0":
            return None

        try:

            numerator, denominator = value.split("/")

            denominator = float(denominator)

            if denominator == 0:
                return None

            return round(
                float(numerator) / denominator,
                3
            )

        except (ValueError, ZeroDivisionError):
            return None

    # -----------------------------------------
    # EXTRACT VIDEO METADATA
    # -----------------------------------------

    def extract(self, file_path: str) -> dict:

        path = Path(file_path)

        if not path.exists():

            raise VideoMetadataError(
                "Video file does not exist."
            )

        if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:

            raise VideoMetadataError(
                "Unsupported video format."
            )

        command = [

            self.ffprobe_path,

            "-v",
            "error",

            "-show_entries",

            (
                "format=format_name,duration,size,bit_rate:"
                "stream=codec_type,codec_name,width,height,"
                "r_frame_rate,avg_frame_rate"
            ),

            "-of",
            "json",

            str(path)

        ]

        try:

            result = subprocess.run(

                command,

                capture_output=True,

                text=True,

                check=True,

                timeout=120

            )

            probe_data = json.loads(
                result.stdout
            )

            format_data = probe_data.get(
                "format",
                {}
            )

            streams = probe_data.get(
                "streams",
                []
            )

            video_stream = next(

                (
                    stream
                    for stream in streams
                    if stream.get("codec_type") == "video"
                ),

                {}

            )

            audio_present = any(

                stream.get("codec_type") == "audio"

                for stream in streams

            )

            metadata = {

                "filename": path.name,

                "extension": path.suffix.lower(),

                "format": format_data.get("format_name"),

                "duration_seconds": float(
                    format_data.get("duration", 0)
                ),

                "width": video_stream.get("width"),

                "height": video_stream.get("height"),

                "codec": video_stream.get("codec_name"),

                "frame_rate": self.parse_frame_rate(
                    video_stream.get("avg_frame_rate")
                    or video_stream.get("r_frame_rate")
                ),

                "audio_present": audio_present,

                "file_size_bytes": path.stat().st_size,

                "bitrate": format_data.get("bit_rate"),

                "metadata_extracted_at": datetime.now().isoformat()

            }

            return metadata

        except FileNotFoundError:

            raise VideoMetadataError(
                "FFprobe was not found. Install FFmpeg and configure PATH."
            )

        except subprocess.TimeoutExpired:

            raise VideoMetadataError(
                "Video metadata extraction timed out."
            )

        except subprocess.CalledProcessError:

            logger.exception(
                "FFprobe could not process the video."
            )

            raise VideoMetadataError(
                "Unable to process video metadata."
            )

        except Exception as error:

            logger.exception(
                "Video metadata extraction failed."
            )

            raise VideoMetadataError(
                "Video metadata extraction failed."
            ) from error


def extract_video_metadata(file_path: str) -> dict:

    extractor = VideoMetadataExtractor()

    return extractor.extract(file_path)