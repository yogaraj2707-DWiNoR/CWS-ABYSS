"""
CWS Media & Information Hub
File: config.py

Central application configuration.
"""

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""

    # -----------------------------------------
    # APPLICATION
    # -----------------------------------------

    APP_NAME: str = "CWS Media & Information Hub"

    APP_VERSION: str = "1.0.0"

    DEBUG: bool = False

    ENVIRONMENT: str = "development"

    # -----------------------------------------
    # SECURITY
    # -----------------------------------------

    SECRET_KEY: str = Field(
        ...,
        min_length=32
    )

    ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # -----------------------------------------
    # DATABASE
    # -----------------------------------------

    DATABASE_URL: str = Field(...)

    # -----------------------------------------
    # GOOGLE DRIVE
    # -----------------------------------------

    GOOGLE_DRIVE_ROOT_FOLDER_ID: Optional[str] = None

    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = None

    # -----------------------------------------
    # AI CONFIGURATION
    # -----------------------------------------

    OPENAI_API_KEY: Optional[str] = None

    OPENAI_MODEL: str = "gpt-4o-mini"

    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"

    # -----------------------------------------
    # FILE CONFIGURATION
    # -----------------------------------------

    MAX_UPLOAD_SIZE_MB: int = 50

    ALLOWED_IMAGE_EXTENSIONS: tuple = (
        ".jpg",
        ".jpeg",
        ".png",
        ".webp"
    )

    ALLOWED_VIDEO_EXTENSIONS: tuple = (
        ".mp4",
        ".mov",
        ".avi",
        ".mkv"
    )

    ALLOWED_DOCUMENT_EXTENSIONS: tuple = (
        ".pdf",
        ".docx",
        ".doc",
        ".txt"
    )

    # -----------------------------------------
    # LOGGING
    # -----------------------------------------

    LOG_LEVEL: str = "INFO"

    # -----------------------------------------
    # PYDANTIC SETTINGS
    # -----------------------------------------

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""

    return Settings()


settings = get_settings()