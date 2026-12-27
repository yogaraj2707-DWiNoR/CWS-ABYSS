"""
CWS Media & Information Hub
File: text_extractor.py

Extracts text from supported document formats.
"""

import logging

from pathlib import Path

from docx import Document
from pptx import Presentation

from app.processors.pdf_extractor import (
    PDFTextExtractor
)


logger = logging.getLogger(__name__)


class TextExtractionError(Exception):
    """Raised when document text extraction fails."""
    pass


class TextExtractor:
    """Extracts text from documents."""

    SUPPORTED_EXTENSIONS = {
        ".txt",
        ".docx",
        ".pptx",
        ".pdf"
    }

    # -----------------------------------------
    # INITIALISATION
    # -----------------------------------------

    def __init__(self):

        self.pdf_extractor = PDFTextExtractor()

    # -----------------------------------------
    # TEXT FILE EXTRACTION
    # -----------------------------------------

    @staticmethod
    def extract_txt(path: Path) -> str:

        try:

            return path.read_text(
                encoding="utf-8",
                errors="replace"
            )

        except Exception as error:

            raise TextExtractionError(
                "Unable to extract TXT content."
            ) from error

    # -----------------------------------------
    # WORD DOCUMENT EXTRACTION
    # -----------------------------------------

    @staticmethod
    def extract_docx(path: Path) -> str:

        try:

            document = Document(str(path))

            extracted_parts = []

            for paragraph in document.paragraphs:

                if paragraph.text.strip():

                    extracted_parts.append(
                        paragraph.text
                    )

            # Extract table content.

            for table in document.tables:

                for row in table.rows:

                    row_text = " | ".join(

                        cell.text.strip()

                        for cell in row.cells

                    )

                    if row_text.strip():

                        extracted_parts.append(
                            row_text
                        )

            return "\n".join(
                extracted_parts
            )

        except Exception as error:

            raise TextExtractionError(
                "Unable to extract Word document content."
            ) from error

    # -----------------------------------------
    # POWERPOINT EXTRACTION
    # -----------------------------------------

    @staticmethod
    def extract_pptx(path: Path) -> str:

        try:

            presentation = Presentation(
                str(path)
            )

            extracted_parts = []

            for slide_number, slide in enumerate(
                presentation.slides,
                start=1
            ):

                extracted_parts.append(
                    f"Slide {slide_number}"
                )

                for shape in slide.shapes:

                    if hasattr(shape, "text"):

                        if shape.text.strip():

                            extracted_parts.append(
                                shape.text
                            )

                    if shape.has_table:

                        for row in shape.table.rows:

                            row_text = " | ".join(

                                cell.text.strip()

                                for cell in row.cells

                            )

                            extracted_parts.append(
                                row_text
                            )

            return "\n".join(
                extracted_parts
            )

        except Exception as error:

            raise TextExtractionError(
                "Unable to extract PowerPoint content."
            ) from error

    # -----------------------------------------
    # MAIN EXTRACTION FUNCTION
    # -----------------------------------------

    def extract(self, file_path: str) -> dict:

        path = Path(file_path)

        if not path.exists():

            raise TextExtractionError(
                "Document does not exist."
            )

        extension = path.suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:

            raise TextExtractionError(
                f"Unsupported document format: {extension}"
            )

        try:

            if extension == ".txt":

                extracted_text = self.extract_txt(path)

            elif extension == ".docx":

                extracted_text = self.extract_docx(path)

            elif extension == ".pptx":

                extracted_text = self.extract_pptx(path)

            elif extension == ".pdf":

                pdf_result = self.pdf_extractor.extract(
                    str(path)
                )

                extracted_text = pdf_result["text"]

            else:

                raise TextExtractionError(
                    "Unsupported document format."
                )

            return {

                "filename": path.name,

                "extension": extension,

                "text": extracted_text,

                "character_count": len(extracted_text),

                "word_count": len(extracted_text.split()),

                "extraction_method": extension.replace(".", "")

            }

        except TextExtractionError:
            raise

        except Exception as error:

            logger.exception(
                "Document text extraction failed."
            )

            raise TextExtractionError(
                "Unable to extract document text."
            ) from error


def extract_document_text(file_path: str) -> dict:

    extractor = TextExtractor()

    return extractor.extract(file_path)