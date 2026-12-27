"""
CWS Media & Information Hub
File: pdf_extractor.py

Extracts text from PDF documents.
"""

import logging

from pathlib import Path
from pypdf import PdfReader


logger = logging.getLogger(__name__)


class PDFExtractionError(Exception):
    """Raised when PDF extraction fails."""
    pass


class PDFTextExtractor:
    """Extracts text from PDF files."""

    # -----------------------------------------
    # INITIALISATION
    # -----------------------------------------

    def __init__(self):

        self.supported_extension = ".pdf"

    # -----------------------------------------
    # EXTRACT PDF TEXT
    # -----------------------------------------

    def extract(self, file_path: str) -> dict:

        path = Path(file_path)

        if not path.exists():

            raise PDFExtractionError(
                "PDF file does not exist."
            )

        if path.suffix.lower() != self.supported_extension:

            raise PDFExtractionError(
                "The supplied file is not a PDF."
            )

        try:

            reader = PdfReader(str(path))

            if reader.is_encrypted:

                raise PDFExtractionError(
                    "Encrypted PDF files are not supported."
                )

            pages = []

            full_text = []

            for page_number, page in enumerate(
                reader.pages,
                start=1
            ):

                page_text = page.extract_text() or ""

                pages.append({

                    "page_number": page_number,

                    "text": page_text

                })

                full_text.append(
                    page_text
                )

            combined_text = "\n\n".join(
                full_text
            )

            return {

                "filename": path.name,

                "total_pages": len(reader.pages),

                "text": combined_text,

                "pages": pages,

                "character_count": len(combined_text),

                "extraction_method": "pypdf"

            }

        except PDFExtractionError:
            raise

        except Exception as error:

            logger.exception(
                "PDF text extraction failed."
            )

            raise PDFExtractionError(
                "Unable to extract PDF text."
            ) from error


def extract_pdf_text(file_path: str) -> dict:

    extractor = PDFTextExtractor()

    return extractor.extract(file_path)