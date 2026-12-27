"""
Collection Schemas
"""

from datetime import datetime
from typing import Optional, List

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class CollectionBase(BaseModel):

    name: str = Field(min_length=2, max_length=255)

    description: Optional[str] = None

    is_public: bool = False


class CollectionCreate(CollectionBase):

    media_ids: List[int] = Field(default_factory=list)

    document_ids: List[int] = Field(default_factory=list)


class CollectionUpdate(BaseModel):

    name: Optional[str] = None

    description: Optional[str] = None

    media_ids: Optional[List[int]] = None

    document_ids: Optional[List[int]] = None

    is_public: Optional[bool] = None


class CollectionResponse(CollectionBase):

    id: int

    owner_id: int

    media_ids: List[int] = Field(default_factory=list)

    document_ids: List[int] = Field(default_factory=list)

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)