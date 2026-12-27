"""
User Model

Stores users registered in the CWS Media & Information Hub.
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    google_email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=True,
    )

    hashed_password = Column(String(255), nullable=True)

    role = Column(
        String(50),
        default="staff",
        nullable=False,
    )

    department = Column(String(150), nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)

    is_admin = Column(Boolean, default=False, nullable=False)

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

    collections = relationship(
        "Collection",
        back_populates="owner",
        cascade="all, delete-orphan",
    )

    audit_logs = relationship(
        "AuditLog",
        back_populates="user",
    )

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"