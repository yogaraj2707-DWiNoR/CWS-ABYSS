
"""
CWS Media & Information Hub
File: search.py

Global search API routes.
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_db,
    get_current_active_user,
)

from app.services.search_service import SearchService


router = APIRouter(
    prefix="/search",
    tags=["Global Search"],
)


@router.get("/")
def global_search(
    query: str = Query(..., min_length=1),
    search_type: str = Query(
        "all",
        pattern="^(all|media|information)$",
    ),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = SearchService(db)

    try:
        return service.global_search(
            query=query,
            search_type=search_type,
            user=current_user,
            page=page,
            page_size=page_size,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/suggestions")
def search_suggestions(
    query: str = Query(..., min_length=2),
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = SearchService(db)

    return service.get_suggestions(
        query=query,
        user=current_user,
    )


@router.get("/advanced")
def advanced_search(
    query: Optional[str] = None,
    species: Optional[str] = None,
    location: Optional[str] = None,
    programme: Optional[str] = None,
    document_category: Optional[str] = None,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = SearchService(db)

    return service.advanced_search(
        user=current_user,
        query=query,
        species=species,
        location=location,
        programme=programme,
        document_category=document_category,
    )
