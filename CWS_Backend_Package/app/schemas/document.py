"""
Document Schemas
"""

from datetime import datetime
from typing import Optional, List, Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class DocumentBase(BaseModel):

    title: str

    description: Optional[str] = None

    category: Optional[str] = None

    programme: Optional[str] = None

    tags: List[str] = Field(default_factory=list)


class DocumentCreate(DocumentBase):

    google_drive_file_id: str

    google_drive_url: Optional[str] = None


class DocumentUpdate(BaseModel):

    title: Optional[str] = None

    description: Optional[str] = None

    category: Optional[str] = None

    programme: Optional[str] = None

    tags: Optional[List[str]] = None

    verification_status: Optional[str] = None


class DocumentResponse(DocumentBase):

    id: int

    google_drive_file_id: str

    google_drive_url: Optional[str] = None

    filename: Optional[str] = None

    file_type: Optional[str] = None

    is_verified: bool

    verification_status: str

    version_number: int

    extraction_status: str

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentSearchFilter(BaseModel):

    query: Optional[str] = None

    category: Optional[str] = None

    programme: Optional[str] = None

    is_verified: Optional[bool] = None

    page: int = Field(default=1, ge=1)

    page_size: int = Field(default=20, ge=1, le=100)


class DocumentSnippet(BaseModel):

    text: str

    page_number: Optional[int] = None


class DocumentInformationResult(BaseModel):

    document_id: int

    title: str

    answer: Optional[str] = None

    snippets: List[DocumentSnippet] = Field(
        default_factory=list
    )

    google_drive_url: Optional[str] = None

    is_verified: bool = False

    verification_status: str = "pending"