"""
Document Model

Stores indexed information from official CWS documents.
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    BigInteger,
    Boolean,
    JSON,
)

from sqlalchemy.sql import func

from app.database.base import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)

    google_drive_file_id = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    title = Column(String(500), nullable=False)

    description = Column(Text, nullable=True)

    category = Column(String(255), nullable=True)

    programme = Column(String(255), nullable=True)

    filename = Column(String(500), nullable=True)

    file_type = Column(String(50), nullable=True)

    mime_type = Column(String(150), nullable=True)

    file_size = Column(BigInteger, nullable=True)

    extracted_text = Column(Text, nullable=True)

    extracted_pages = Column(JSON, nullable=True)

    tags = Column(JSON, nullable=True, default=list)

    # Original Drive information
    google_drive_url = Column(String(1000), nullable=True)

    drive_modified_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Document verification
    is_verified = Column(
        Boolean,
        default=False,
        nullable=False,
    )

    verification_status = Column(
        String(50),
        default="pending",
        nullable=False,
    )

    verified_by = Column(Integer, nullable=True)

    verified_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    version_number = Column(
        Integer,
        default=1,
        nullable=False,
    )

    # Processing information
    extraction_status = Column(
        String(50),
        default="pending",
        nullable=False,
    )

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    def __repr__(self):
        return f"<Document(id={self.id}, title={self.title})>"