"""
CWS Media & Information Hub
File: dashboard.py

Dashboard API routes. Recent media is filtered against the signed-in
user's current Google Drive permissions before it is returned.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_current_active_user
from app.services.dashboard_service import DashboardService
from app.integrations.google_drive.permissions import GoogleDrivePermissionService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _visible_media(records, user):
    """Fail closed when the user's Drive identity or permission check is unavailable."""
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
def get_dashboard(
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = DashboardService(db)
    data = service.get_dashboard_data(user=current_user)
    data["recent_media"] = _visible_media(data.get("recent_media", []), current_user)
    return data


@router.get("/stats")
def get_dashboard_stats(
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = DashboardService(db)
    return service.get_statistics(user=current_user)


@router.get("/recent-media")
def get_recent_media(
    limit: int = Query(10, ge=1, le=100),
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = DashboardService(db)
    records = service.get_recent_media(user=current_user, limit=limit)
    return _visible_media(records, current_user)


@router.get("/information-highlights")
def get_information_highlights(
    limit: int = Query(10, ge=1, le=100),
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = DashboardService(db)
    return service.get_information_highlights(user=current_user, limit=limit)
