"""
CWS Media & Information Hub
File: connection.py

Manages PostgreSQL database connections and sessions.
"""

import logging

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings


logger = logging.getLogger(__name__)


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

DATABASE_URL = settings.DATABASE_URL

# --------------------------------------------------
# DATABASE ENGINE
# --------------------------------------------------

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=1800,
    echo=settings.DEBUG
)


# --------------------------------------------------
# SESSION FACTORY
# --------------------------------------------------

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# --------------------------------------------------
# DATABASE SESSION
# --------------------------------------------------

def get_database_session():
    """
    Create and provide a database session.

    The session is automatically closed after use.
    """

    db = SessionLocal()

    try:
        yield db

    except SQLAlchemyError:

        db.rollback()

        logger.exception(
            "Database operation failed."
        )

        raise

    finally:

        db.close()


# --------------------------------------------------
# DATABASE CONNECTION TEST
# --------------------------------------------------

def test_database_connection() -> bool:
    """
    Check whether PostgreSQL is reachable.
    """

    try:

        from sqlalchemy import text

        with engine.connect() as connection:

            connection.execute(
                text("SELECT 1")
            )

        logger.info(
            "PostgreSQL database connection successful."
        )

        return True

    except SQLAlchemyError:

        logger.exception(
            "Unable to connect to PostgreSQL."
        )

        return False


# --------------------------------------------------
# DATABASE SHUTDOWN
# --------------------------------------------------

def close_database_connection():
    """
    Dispose of database connections during shutdown.
    """

    engine.dispose()

    logger.info(
        "Database connections closed."
    )