"""
CWS Media & Information Hub
Dashboard API routes.

Dashboard media and document records are filtered against the signed-in
user's current Google Drive permissions before they are returned.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_current_active_user
from app.services.dashboard_service import DashboardService
from app.integrations.google_drive.permissions import GoogleDrivePermissionService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _visible_records(records, user):
    """Fail closed if the user identity, Drive ID, or permission check is unavailable."""
    if not records or not getattr(user, "google_email", None):
        return []

    try:
        checker = GoogleDrivePermissionService()
    except Exception:
        return []

    visible = []
    for record in records:
        drive_id = getattr(record, "google_drive_file_id", None)
        if not drive_id:
            continue
        try:
            if checker.has_file_access(user, drive_id):
                visible.append(record)
        except Exception:
            # A permission lookup failure must never expose cached metadata.
            continue
    return visible


@router.get("/")
def get_dashboard(
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = DashboardService(db)
    data = service.get_dashboard_data(user=current_user)
    data["recent_media"] = _visible_records(
        data.get("recent_media", []), current_user
    )
    data["recent_documents"] = _visible_records(
        data.get("recent_documents", []), current_user
    )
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
    return _visible_records(records, current_user)


@router.get("/information-highlights")
def get_information_highlights(
    limit: int = Query(10, ge=1, le=100),
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = DashboardService(db)
    records = service.get_information_highlights(user=current_user, limit=limit)
    return _visible_records(records, current_user)
