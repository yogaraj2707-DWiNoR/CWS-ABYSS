"""
CWS Media & Information Hub
File: document_processor.py

Coordinates institutional document processing.
"""

import logging

from pathlib import Path
from datetime import datetime

from app.processors.text_extractor import (
    TextExtractor
)

from app.processors.pdf_extractor import (
    PDFTextExtractor
)


logger = logging.getLogger(__name__)


class DocumentProcessingError(Exception):
    """Raised when document processing fails."""
    pass


class DocumentProcessor:
    """Processes institutional documents."""

    SUPPORTED_EXTENSIONS = {
        ".pdf",
        ".docx",
        ".doc",
        ".txt",
        ".pptx"
    }

    # -----------------------------------------
    # INITIALISATION
    # -----------------------------------------

    def __init__(self):

        self.text_extractor = TextExtractor()

        self.pdf_extractor = PDFTextExtractor()

    # -----------------------------------------
    # BASIC DOCUMENT METADATA
    # -----------------------------------------

    @staticmethod
    def extract_basic_metadata(path: Path) -> dict:

        stat = path.stat()

        return {

            "filename": path.name,

            "extension": path.suffix.lower(),

            "file_size_bytes": stat.st_size,

            "last_modified": datetime.fromtimestamp(
                stat.st_mtime
            ).isoformat(),

            "processed_at": datetime.now().isoformat()

        }

    # -----------------------------------------
    # DOCUMENT PROCESSING
    # -----------------------------------------

    def process(self, file_path: str) -> dict:

        path = Path(file_path)

        if not path.exists():

            raise DocumentProcessingError(
                "Document file does not exist."
            )

        extension = path.suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:

            raise DocumentProcessingError(
                f"Unsupported document format: {extension}"
            )

        # Legacy .doc files are not supported by
        # python-docx. They must first be converted
        # to DOCX or PDF.

        if extension == ".doc":

            raise DocumentProcessingError(
                "Legacy DOC files must be converted to DOCX or PDF first."
            )

        try:

            basic_metadata = self.extract_basic_metadata(
                path
            )

            extracted_content = self.text_extractor.extract(
                str(path)
            )

            document_text = extracted_content["text"]

            result = {

                "success": True,

                "document": {

                    **basic_metadata,

                    "text": document_text,

                    "character_count": len(document_text),

                    "word_count": len(document_text.split()),

                    "extraction_method": (
                        extracted_content["extraction_method"]
                    )

                }

            }

            logger.info(
                "Document processed successfully: %s",
                path.name
            )

            return result

        except Exception as error:

            logger.exception(
                "Document processing failed: %s",
                path.name
            )

            raise DocumentProcessingError(
                "Unable to process document."
            ) from error


def process_document(file_path: str) -> dict:

    processor = DocumentProcessor()

    return processor.process(file_path)