"""
Metadata Model

Stores additional structured metadata associated
with media and documents.
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    JSON,
)

from sqlalchemy.sql import func

from app.database.base import Base


class MetadataRecord(Base):
    __tablename__ = "metadata_records"

    id = Column(Integer, primary_key=True, index=True)

    media_id = Column(
        Integer,
        ForeignKey("media.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    document_id = Column(
        Integer,
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    key = Column(String(255), nullable=False)

    value = Column(JSON, nullable=True)

    description = Column(Text, nullable=True)

    source = Column(
        String(100),
        default="manual",
        nullable=False,
    )

    confidence = Column(Float, nullable=True)

    is_verified = Column(
        Boolean,
        default=False,
        nullable=False,
    )

    verified_by = Column(Integer, nullable=True)

    verified_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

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
        return (
            f"<MetadataRecord("
            f"id={self.id}, key={self.key})>"
        )