
"""
CWS Media & Information Hub
File: collections.py

Saved collections API routes.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_db,
    get_current_active_user,
)

from app.services.collection_service import CollectionService


router = APIRouter(
    prefix="/collections",
    tags=["Collections"]
)


@router.get("/")
def get_collections(
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = CollectionService(db)

    return service.get_user_collections(
        owner_id=current_user.id
    )


@router.post("/")
def create_collection(
    collection_data: dict,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    name = collection_data.get("name")

    if not isinstance(name, str) or not name.strip():
        raise HTTPException(
            status_code=400,
            detail="Collection name is required."
        )

    service = CollectionService(db)

    return service.create_collection(
        owner_id=current_user.id,
        collection_data={
            "name": name.strip(),
            "description": collection_data.get("description"),
        }
    )


@router.get("/{collection_id}")
def get_collection(
    collection_id: int,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = CollectionService(db)

    try:
        collection = service.get_collection(collection_id)
    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="Collection not found."
        )

    # Private collections are visible only to their owner.
    if (
        collection.owner_id != current_user.id
        and not collection.is_public
    ):
        raise HTTPException(
            status_code=404,
            detail="Collection not found."
        )

    return collection


@router.post("/{collection_id}/media/{media_id}")
def add_media_to_collection(
    collection_id: int,
    media_id: int,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = CollectionService(db)

    try:
        return service.add_media(
            collection_id=collection_id,
            owner_id=current_user.id,
            media_id=media_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )
    except PermissionError as exc:
        raise HTTPException(
            status_code=403,
            detail=str(exc)
        )


@router.delete("/{collection_id}/media/{media_id}")
def remove_media_from_collection(
    collection_id: int,
    media_id: int,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = CollectionService(db)

    try:
        return service.remove_media(
            collection_id=collection_id,
            owner_id=current_user.id,
            media_id=media_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )
    except PermissionError as exc:
        raise HTTPException(
            status_code=403,
            detail=str(exc)
        )


@router.delete("/{collection_id}")
def delete_collection(
    collection_id: int,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = CollectionService(db)

    try:
        return service.delete_collection(
            collection_id=collection_id,
            owner_id=current_user.id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )
    except PermissionError as exc:
        raise HTTPException(
            status_code=403,
            detail=str(exc)
        )
