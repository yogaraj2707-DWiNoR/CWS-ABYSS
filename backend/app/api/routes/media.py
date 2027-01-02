"""
CWS Media & Information Hub
File: media.py

Wildlife media API routes. Every returned media item is filtered
against the current user's Google Drive access.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_current_active_user
from app.services.media_service import MediaService
from app.services.metadata_service import MetadataService
from app.integrations.google_drive.permissions import GoogleDrivePermissionService

router = APIRouter(prefix="/media", tags=["Media"])


def _visible_media(records, user):
    """Fail closed when Drive access cannot be verified."""
    if not getattr(user, "google_email", None):
        return []
    checker = GoogleDrivePermissionService()
    visible = []
    for record in records:
        drive_id = getattr(record, "google_drive_file_id", None)
        if drive_id and checker.has_file_access(user, drive_id):
            visible.append(record)
    return visible


@router.get("/")
def get_all_media(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = MediaService(db)
    records = service.get_all_media(skip=skip, limit=limit)
    return _visible_media(records, current_user)


@router.get("/search")
def search_media(
    query: Optional[str] = None,
    species: Optional[str] = None,
    location: Optional[str] = None,
    programme: Optional[str] = None,
    media_type: Optional[str] = None,
    photographer: Optional[str] = None,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = MediaService(db)
    filters = {
        "query": query,
        "species": species,
        "location": location,
        "media_type": media_type,
        "photographer": photographer,
    }
    return _visible_media(service.search_media(filters), current_user)


@router.get("/{media_id}")
def get_media_details(
    media_id: int,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = MediaService(db)
    try:
        record = service.get_media(media_id=media_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Media not found.")
    if not _visible_media([record], current_user):
        raise HTTPException(status_code=404, detail="Media not found.")
    return record


@router.get("/{media_id}/metadata")
def get_media_metadata(
    media_id: int,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    media_service = MediaService(db)
    try:
        record = media_service.get_media(media_id=media_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Media not found.")
    if not _visible_media([record], current_user):
        raise HTTPException(status_code=404, detail="Media not found.")

    service = MetadataService(db)
    metadata = service.get_media_metadata(media_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="Media metadata not found.")
    return metadata
