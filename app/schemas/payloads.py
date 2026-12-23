from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr


class RegisterPayload(BaseModel):
    email: EmailStr
    password: str


class UserView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str
    registered_at: datetime


class TokenPair(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenClaims(BaseModel):
    email: Optional[str] = None
    role: Optional[str] = None


class BookCreatePayload(BaseModel):
    title: str
    author: str
    description: Optional[str] = None


class BookView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    description: Optional[str]
    owner_id: int
    added_at: datetime