"""
CWS Media & Information Hub
File: dependencies.py

Shared API dependencies:
- Database session
- Current authenticated user
- Active user validation
- Administrator validation
"""

from typing import Generator

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.database.connection import SessionLocal
from app.core.config import settings
from app.models.user import User


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/auth/login"
)


# --------------------------------------------------
# DATABASE DEPENDENCY
# --------------------------------------------------

def get_db() -> Generator:

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# --------------------------------------------------
# TOKEN VALIDATION
# --------------------------------------------------

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):

    credentials_exception = HTTPException(

        status_code=status.HTTP_401_UNAUTHORIZED,

        detail="Could not validate authentication credentials.",

        headers={
            "WWW-Authenticate": "Bearer"
        }

    )

    try:

        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise credentials_exception

        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            raise credentials_exception

    except JWTError:

        raise credentials_exception

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if user is None:
        raise credentials_exception

    return user


# --------------------------------------------------
# ACTIVE USER VALIDATION
# --------------------------------------------------

def get_current_active_user(
    current_user: User = Depends(get_current_user)
):

    if not current_user.is_active:

        raise HTTPException(

            status_code=status.HTTP_403_FORBIDDEN,

            detail="Your account is inactive."

        )

    return current_user


# --------------------------------------------------
# ADMINISTRATOR VALIDATION
# --------------------------------------------------

def get_admin_user(
    current_user: User = Depends(get_current_active_user)
):

    if current_user.role != "admin":

        raise HTTPException(

            status_code=status.HTTP_403_FORBIDDEN,

            detail="Administrator access required."

        )

    return current_user