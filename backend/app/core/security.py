"""
CWS Media & Information Hub
File: security.py

Authentication and security utilities.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.core.config import settings


# -----------------------------------------
# PASSWORD HASHING
# -----------------------------------------

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password: str) -> str:
    """
    Hash a user's password before database storage.
    """

    if not password:
        raise ValueError("Password cannot be empty.")

    return pwd_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """
    Verify a password against its stored hash.
    """

    if not plain_password or not hashed_password:
        return False

    try:
        return pwd_context.verify(
            plain_password,
            hashed_password
        )

    except (ValueError, TypeError):
        return False


# -----------------------------------------
# JWT TOKEN GENERATION
# -----------------------------------------

def create_access_token(
    subject: str,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Generate a JWT access token.
    """

    if not subject:
        raise ValueError("Token subject is required.")

    if expires_delta is None:

        expires_delta = timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    expire = datetime.now(timezone.utc) + expires_delta

    payload = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.now(timezone.utc)
    }

    encoded_token = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return encoded_token


# -----------------------------------------
# JWT TOKEN DECODING
# -----------------------------------------

def decode_access_token(token: str) -> Optional[dict]:
    """
    Decode and validate a JWT access token.

    Returns the token payload if valid.
    Returns None if invalid or expired.
    """

    try:

        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        if not payload.get("sub"):
            return None

        return payload

    except JWTError:
        return None


# -----------------------------------------
# TOKEN VALIDATION
# -----------------------------------------

def verify_access_token(token: str) -> bool:
    """
    Check whether an access token is valid.
    """

    return decode_access_token(token) is not None