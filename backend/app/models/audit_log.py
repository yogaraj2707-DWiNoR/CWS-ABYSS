"""
Audit Log Model

Records important user activities for accountability
and application monitoring.
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    JSON,
)

from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.base import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    action = Column(String(255), nullable=False)

    resource_type = Column(String(100), nullable=True)

    resource_id = Column(String(255), nullable=True)

    description = Column(Text, nullable=True)

    details = Column(JSON, nullable=True)

    ip_address = Column(String(100), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="audit_logs",
    )

    def __repr__(self):
        return f"<AuditLog(id={self.id}, action={self.action})>"