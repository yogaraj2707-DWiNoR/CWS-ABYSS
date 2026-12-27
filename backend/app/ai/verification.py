"""
CWS Media & Information Hub
File: verification.py

Handles verification metadata for AI-generated information.
"""

from enum import Enum
from typing import Optional, List

from pydantic import BaseModel, Field


class VerificationStatus(str, Enum):

    UNVERIFIED = "UNVERIFIED"

    PENDING_REVIEW = "PENDING_REVIEW"

    VERIFIED = "VERIFIED"

    OUTDATED = "OUTDATED"

    REJECTED = "REJECTED"


class VerificationRecord(BaseModel):
    """Represents the verification state of information."""

    content_id: str

    status: VerificationStatus = (
        VerificationStatus.UNVERIFIED
    )

    source_document: Optional[str] = None

    source_page: Optional[int] = None

    source_section: Optional[str] = None

    document_version: Optional[str] = None

    verified_by: Optional[str] = None

    verified_at: Optional[str] = None

    notes: Optional[str] = None


class VerificationService:
    """Manages verification status and source metadata."""

    @staticmethod
    def create_pending_record(
        content_id: str,
        source_document: Optional[str] = None,
        source_page: Optional[int] = None,
        source_section: Optional[str] = None,
        document_version: Optional[str] = None
    ) -> VerificationRecord:

        return VerificationRecord(

            content_id=content_id,

            status=VerificationStatus.PENDING_REVIEW,

            source_document=source_document,

            source_page=source_page,

            source_section=source_section,

            document_version=document_version

        )

    @staticmethod
    def verify_record(
        record: VerificationRecord,
        verified_by: str,
        verified_at: str,
        notes: Optional[str] = None
    ) -> VerificationRecord:

        if not verified_by or not verified_by.strip():

            raise ValueError(
                "A verifier must be identified."
            )

        if not verified_at or not verified_at.strip():

            raise ValueError(
                "Verification timestamp is required."
            )

        if record.status == VerificationStatus.REJECTED:

            raise ValueError(
                "Rejected information cannot be verified "
                "without first being reviewed again."
            )

        if not record.source_document:

            raise ValueError(
                "A source document is required."
            )

        record.status = VerificationStatus.VERIFIED

        record.verified_by = verified_by

        record.verified_at = verified_at

        record.notes = notes

        return record

    @staticmethod
    def mark_outdated(
        record: VerificationRecord,
        notes: Optional[str] = None
    ) -> VerificationRecord:

        record.status = VerificationStatus.OUTDATED

        record.notes = notes

        return record

    @staticmethod
    def reject_record(
        record: VerificationRecord,
        notes: str
    ) -> VerificationRecord:

        if not notes or not notes.strip():

            raise ValueError(
                "A reason for rejection is required."
            )

        record.status = VerificationStatus.REJECTED

        record.notes = notes

        return record

    @staticmethod
    def get_verification_summary(
        records: List[VerificationRecord]
    ) -> dict:

        summary = {
            status.value: 0
            for status in VerificationStatus
        }

        for record in records:

            summary[record.status.value] += 1

        summary["TOTAL"] = len(records)

        return summary


def get_verification_service():

    return VerificationService()