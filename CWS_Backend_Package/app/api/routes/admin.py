
"""
CWS Media & Information Hub
File: admin.py

Administrator API routes.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_db,
    get_admin_user
)

from app.services.metadata_service import MetadataService

from app.integrations.google_drive.sync_service import (
    SyncService
)


router = APIRouter(
    prefix="/admin",
    tags=["Administration"]
)


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

@router.get("/")
def admin_dashboard(
    admin=Depends(get_admin_user)
):

    return {
        "message": "Administrator access granted.",
        "admin_id": admin.id,
        "admin_name": admin.name
    }


# --------------------------------------------------
# START GOOGLE DRIVE SYNCHRONISATION
# --------------------------------------------------

@router.post("/sync")
def start_drive_sync(
    admin=Depends(get_admin_user),
    db: Session = Depends(get_db)
):

    service = SyncService(db)

    return service.start_sync(
        initiated_by=admin.id
    )


# --------------------------------------------------
# GET SYNCHRONISATION STATUS
# --------------------------------------------------

@router.get("/sync/status")
def get_sync_status(
    admin=Depends(get_admin_user),
    db: Session = Depends(get_db)
):

    service = SyncService(db)

    return service.get_sync_status()


# --------------------------------------------------
# METADATA MANAGEMENT
# --------------------------------------------------

@router.get("/metadata/pending")
def get_pending_metadata(
    admin=Depends(get_admin_user),
    db: Session = Depends(get_db)
):

    service = MetadataService(db)

    return service.get_pending_metadata()


# --------------------------------------------------
# UPDATE METADATA
# --------------------------------------------------

@router.patch("/metadata/{metadata_id}")
def update_metadata(
    metadata_id: int,
    metadata_data: dict,
    admin=Depends(get_admin_user),
    db: Session = Depends(get_db)
):

    service = MetadataService(db)

    try:
        result = service.update_metadata(
            metadata_id=metadata_id,
            update_data=metadata_data
        )

        return result

    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="Metadata record not found."
        )
