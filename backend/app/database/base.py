"""
CWS Media & Information Hub
File: base.py

Defines the SQLAlchemy declarative base
for all database models.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Common base class for all database models.

    Every model inside app/models/ should inherit
    from this class.
    """

    pass