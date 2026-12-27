"""
Search Schemas

Defines request and response structures
for the global search system.
"""

from typing import Optional, List, Any, Dict

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):

    query: str = Field(min_length=1, max_length=500)

    search_type: str = "all"

    media_type: Optional[str] = None

    species: Optional[str] = None

    location: Optional[str] = None

    programme: Optional[str] = None

    category: Optional[str] = None

    page: int = Field(default=1, ge=1)

    page_size: int = Field(default=20, ge=1, le=100)


class SearchResultItem(BaseModel):

    id: int

    title: str

    result_type: str

    description: Optional[str] = None

    source_url: Optional[str] = None

    score: Optional[float] = None

    metadata: Dict[str, Any] = Field(default_factory=dict)


class SearchResponse(BaseModel):

    query: str

    total_results: int

    page: int

    page_size: int

    results: List[SearchResultItem] = Field(
        default_factory=list
    )


class SearchSuggestionResponse(BaseModel):

    suggestions: List[str] = Field(default_factory=list)