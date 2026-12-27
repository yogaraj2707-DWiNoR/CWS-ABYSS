from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.models.user import User
from app.core.config import settings


# ==========================================
# PASSWORD SECURITY
# ==========================================

password_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password: str) -> str:
    """Generate a secure hash of a user's password."""
    return password_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """Verify a password against its stored hash."""
    return password_context.verify(
        plain_password,
        hashed_password
    )


# ==========================================
# JWT TOKEN MANAGEMENT
# ==========================================

def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
) -> str:
    """Generate a JWT access token."""

    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=getattr(
                settings,
                "ACCESS_TOKEN_EXPIRE_MINUTES",
                30
            )
        )

    to_encode.update({"exp": expire})

    secret_key = settings.SECRET_KEY
    algorithm = getattr(settings, "ALGORITHM", "HS256")

    return jwt.encode(
        to_encode,
        secret_key,
        algorithm=algorithm
    )


def decode_access_token(token: str) -> Optional[dict]:
    """Decode and validate a JWT token."""

    try:
        return jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[
                getattr(settings, "ALGORITHM", "HS256")
            ]
        )

    except JWTError:
        return None


# ==========================================
# AUTHENTICATION SERVICE
# ==========================================

class AuthService:

    def __init__(self, db: Session):
        self.db = db

    # --------------------------------------
    # GET USER
    # --------------------------------------

    def get_user_by_email(self, email: str) -> Optional[User]:

        return (
            self.db.query(User)
            .filter(User.email == email.lower().strip())
            .first()
        )

    def get_user_by_id(self, user_id: int) -> Optional[User]:

        return (
            self.db.query(User)
            .filter(User.id == user_id)
            .first()
        )

    # --------------------------------------
    # REGISTER USER
    # --------------------------------------

    def register_user(
        self,
        name: str,
        email: str,
        password: str,
        google_email: Optional[str] = None,
        department: Optional[str] = None,
        role: str = "staff"
    ) -> User:

        email = email.lower().strip()

        existing_user = self.get_user_by_email(email)

        if existing_user:
            raise ValueError("An account with this email already exists.")

        if len(password) < 8:
            raise ValueError(
                "Password must contain at least 8 characters."
            )

        allowed_roles = {"staff", "admin", "reviewer"}

        if role not in allowed_roles:
            raise ValueError("Invalid user role.")

        new_user = User(
            name=name.strip(),
            email=email,
            google_email=google_email,
            hashed_password=hash_password(password),
            department=department,
            role=role,
            is_active=True,
            is_admin=(role == "admin")
        )

        self.db.add(new_user)

        try:
            self.db.commit()
            self.db.refresh(new_user)

        except Exception:
            self.db.rollback()
            raise

        return new_user

    # --------------------------------------
    # AUTHENTICATE USER
    # --------------------------------------

    def authenticate_user(
        self,
        email: str,
        password: str
    ) -> Optional[User]:

        user = self.get_user_by_email(email)

        if not user:
            return None

        if not verify_password(
            password,
            user.hashed_password
        ):
            return None

        if not user.is_active:
            return None

        return user

    # --------------------------------------
    # LOGIN
    # --------------------------------------

    def login_user(
        self,
        email: str,
        password: str
    ) -> dict:

        user = self.authenticate_user(email, password)

        if not user:
            raise ValueError("Invalid email or password.")

        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "email": user.email,
                "role": user.role
            }
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role,
                "is_active": user.is_active
            }
        }

    # --------------------------------------
    # GET AUTHENTICATED USER
    # --------------------------------------

    def get_authenticated_user(
        self,
        token: str
    ) -> Optional[User]:

        payload = decode_access_token(token)

        if not payload:
            return None

        user_id = payload.get("sub")

        if not user_id:
            return None

        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            return None

        user = self.get_user_by_id(user_id)

        if not user or not user.is_active:
            return None

        return user

    # --------------------------------------
    # CHANGE PASSWORD
    # --------------------------------------

    def change_password(
        self,
        user_id: int,
        current_password: str,
        new_password: str
    ) -> bool:

        user = self.get_user_by_id(user_id)

        if not user:
            return False

        if not verify_password(
            current_password,
            user.hashed_password
        ):
            return False

        if len(new_password) < 8:
            raise ValueError(
                "New password must contain at least 8 characters."
            )

        user.hashed_password = hash_password(new_password)

        try:
            self.db.commit()
            self.db.refresh(user)

        except Exception:
            self.db.rollback()
            raise

        return True

    # --------------------------------------
    # DEACTIVATE USER
    # --------------------------------------

    def deactivate_user(self, user_id: int) -> bool:

        user = self.get_user_by_id(user_id)

        if not user:
            return False

        user.is_active = False

        try:
            self.db.commit()
            return True

        except Exception:
            self.db.rollback()
            raise