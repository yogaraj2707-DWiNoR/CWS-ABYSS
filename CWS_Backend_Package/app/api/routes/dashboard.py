"""
CWS Media & Information Hub
File: dashboard.py

Dashboard API routes.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_db,
    get_current_active_user
)

from app.services.dashboard_service import DashboardService


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


# --------------------------------------------------
# DASHBOARD OVERVIEW
# --------------------------------------------------

@router.get("/")
def get_dashboard(
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db)
):

    service = DashboardService(db)

    return service.get_dashboard_data(
        user=current_user
    )


# --------------------------------------------------
# DASHBOARD STATISTICS
# --------------------------------------------------

@router.get("/stats")
def get_dashboard_stats(
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db)
):

    service = DashboardService(db)

    return service.get_statistics(
        user=current_user
    )


# --------------------------------------------------
# RECENT MEDIA
# --------------------------------------------------

@router.get("/recent-media")
def get_recent_media(
    limit: int = 10,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db)
):

    service = DashboardService(db)

    return service.get_recent_media(

        user=current_user,

        limit=limit

    )


# --------------------------------------------------
# INFORMATION HIGHLIGHTS
# --------------------------------------------------

@router.get("/information-highlights")
def get_information_highlights(
    limit: int = 10,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db)
):

    service = DashboardService(db)

    return service.get_information_highlights(

        user=current_user,

        limit=limit

    )