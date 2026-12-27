
"""
CWS Media & Information Hub
File: information.py

Information retrieval API routes.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_db,
    get_current_active_user,
)

from app.services.information_service import InformationService
from app.ai.ai_service import AIServiceError
from app.ai.document_qa import DocumentQAError


router = APIRouter(
    prefix="/information",
    tags=["Information"]
)


class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=1)


# --------------------------------------------------
# DOCUMENT LISTING
# --------------------------------------------------

@router.get("/documents")
def get_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = InformationService(db)

    return service.get_documents(
        user=current_user,
        skip=skip,
        limit=limit,
    )


# --------------------------------------------------
# DOCUMENT SEARCH
# --------------------------------------------------

@router.get("/search")
def search_information(
    query: str = Query(..., min_length=1),
    category: Optional[str] = None,
    verification_status: Optional[str] = None,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = InformationService(db)

    return service.search_information(
        user=current_user,
        query=query,
        category=category,
        verification_status=verification_status,
    )


# --------------------------------------------------
# QUESTION ANSWERING WITH SOURCE EVIDENCE
# --------------------------------------------------

@router.post("/ask")
def ask_information_question(
    request: QuestionRequest,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    service = InformationService(db)

    try:
        return service.answer_question(
            user=current_user,
            question=question,
        )

    except NotImplementedError as exc:
        raise HTTPException(
            status_code=501,
            detail=str(exc),
        )

    except AIServiceError:
        raise HTTPException(
            status_code=503,
            detail="The AI service is unavailable or not configured."
        )

    except DocumentQAError:
        raise HTTPException(
            status_code=502,
            detail="The question-answering service could not process the available evidence."
        )


# --------------------------------------------------
# DOCUMENT DETAILS
# --------------------------------------------------

@router.get("/documents/{document_id}")
def get_document_details(
    document_id: int,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = InformationService(db)

    document = service.get_document_by_id(
        document_id=document_id,
        user=current_user,
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return document


# --------------------------------------------------
# DOCUMENT VERSION HISTORY
# --------------------------------------------------

@router.get("/documents/{document_id}/versions")
def get_document_versions(
    document_id: int,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = InformationService(db)

    versions = service.get_document_versions(
        document_id=document_id,
        user=current_user,
    )

    if versions.get("message") == "Document not found.":
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return versions
