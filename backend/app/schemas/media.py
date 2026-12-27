"""
Media Schemas
"""

from datetime import datetime
from typing import Optional, List, Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class MediaBase(BaseModel):

    filename: str

    title: Optional[str] = None

    description: Optional[str] = None

    media_type: str

    mime_type: Optional[str] = None

    species: Optional[str] = None

    scientific_name: Optional[str] = None

    behaviour: Optional[str] = None

    location: Optional[str] = None

    programme: Optional[str] = None

    photographer: Optional[str] = None

    tags: List[str] = Field(default_factory=list)

    usage_rights: Optional[str] = None

    rights_notes: Optional[str] = None


class MediaCreate(MediaBase):

    google_drive_file_id: str

    google_drive_url: Optional[str] = None


class MediaUpdate(BaseModel):

    title: Optional[str] = None

    description: Optional[str] = None

    species: Optional[str] = None

    scientific_name: Optional[str] = None

    behaviour: Optional[str] = None

    location: Optional[str] = None

    programme: Optional[str] = None

    photographer: Optional[str] = None

    tags: Optional[List[str]] = None

    usage_rights: Optional[str] = None

    rights_notes: Optional[str] = None

    verification_status: Optional[str] = None


class MediaResponse(MediaBase):

    id: int

    google_drive_file_id: str

    google_drive_url: Optional[str] = None

    file_size: Optional[int] = None

    width: Optional[int] = None

    height: Optional[int] = None

    duration: Optional[float] = None

    thumbnail_path: Optional[str] = None

    verification_status: str

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MediaSearchFilter(BaseModel):

    query: Optional[str] = None

    species: Optional[str] = None

    location: Optional[str] = None

    programme: Optional[str] = None

    photographer: Optional[str] = None

    media_type: Optional[str] = None

    date_from: Optional[datetime] = None

    date_to: Optional[datetime] = None

    page: int = Field(default=1, ge=1)

    page_size: int = Field(default=20, ge=1, le=100)