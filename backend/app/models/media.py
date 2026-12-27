"""
Media Model

Stores indexed metadata for wildlife images and videos.
Original media files remain in Google Drive.
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    BigInteger,
    Float,
    Boolean,
    JSON,
)

from sqlalchemy.sql import func

from app.database.base import Base


class Media(Base):
    __tablename__ = "media"

    id = Column(Integer, primary_key=True, index=True)

    google_drive_file_id = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    filename = Column(String(500), nullable=False)

    title = Column(String(500), nullable=True)

    description = Column(Text, nullable=True)

    media_type = Column(
        String(50),
        nullable=False,
    )

    mime_type = Column(String(150), nullable=True)

    file_extension = Column(String(20), nullable=True)

    file_size = Column(BigInteger, nullable=True)

    # Wildlife information
    species = Column(String(255), nullable=True)

    scientific_name = Column(String(255), nullable=True)

    behaviour = Column(String(255), nullable=True)

    location = Column(String(500), nullable=True)

    programme = Column(String(255), nullable=True)

    photographer = Column(String(255), nullable=True)

    tags = Column(JSON, nullable=True, default=list)

    # Technical metadata
    width = Column(Integer, nullable=True)

    height = Column(Integer, nullable=True)

    duration = Column(Float, nullable=True)

    camera_make = Column(String(255), nullable=True)

    camera_model = Column(String(255), nullable=True)

    capture_date = Column(DateTime(timezone=True), nullable=True)

    thumbnail_path = Column(String(1000), nullable=True)

    # Original Drive information
    google_drive_url = Column(String(1000), nullable=True)

    drive_modified_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Rights and verification
    usage_rights = Column(String(255), nullable=True)

    rights_notes = Column(Text, nullable=True)

    metadata_source = Column(
        String(50),
        default="unknown",
        nullable=False,
    )

    verification_status = Column(
        String(50),
        default="pending",
        nullable=False,
    )

    is_active = Column(Boolean, default=True, nullable=False)

    # Indexing timestamps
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
        return f"<Media(id={self.id}, filename={self.filename})>"