"""
CWS Media & Information Hub
File: auth.py

Authentication API routes.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_db,
    get_current_active_user
)

from app.services.auth_service import AuthService
from app.schemas.auth import UserRegister, UserResponse


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)
# --------------------------------------------------
# USER REGISTRATION
# --------------------------------------------------

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    auth_service = AuthService(db)

    try:
        new_user = auth_service.register_user(
            name=user_data.name,
            email=user_data.email,
            password=user_data.password,
            google_email=user_data.google_email,
            department=user_data.department
        )
        return new_user

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# --------------------------------------------------
# USER LOGIN
# --------------------------------------------------

@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    auth_service = AuthService(db)

    try:
        result = auth_service.login_user(
            email=form_data.username,
            password=form_data.password
        )
        return result

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"}
        )


# --------------------------------------------------
# CURRENT USER
# --------------------------------------------------

@router.get("/me")
def get_my_profile(
    current_user=Depends(get_current_active_user)
):
       return {
    "id": current_user.id,
    "name": current_user.name,
    "email": current_user.email,
    "role": current_user.role,
    "is_active": current_user.is_active
}
    