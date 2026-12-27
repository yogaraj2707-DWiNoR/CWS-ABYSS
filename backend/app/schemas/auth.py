"""
Authentication Schemas
"""

from typing import Optional

from pydantic import (
    BaseModel,
    EmailStr,
    ConfigDict,
    Field,
)


class UserLogin(BaseModel):

    email: EmailStr

    password: str = Field(min_length=1)


class UserRegister(BaseModel):

    name: str = Field(min_length=2, max_length=150)

    email: EmailStr

    password: str = Field(min_length=8)

    google_email: Optional[EmailStr] = None

    department: Optional[str] = None


class UserResponse(BaseModel):

    id: int

    name: str

    email: EmailStr

    google_email: Optional[EmailStr] = None

    role: str

    department: Optional[str] = None

    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"

    user: Optional[UserResponse] = None


class TokenData(BaseModel):

    user_id: Optional[int] = None

    email: Optional[str] = None