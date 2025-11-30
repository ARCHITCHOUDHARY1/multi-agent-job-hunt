"""Pydantic models for Authentication."""
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class Token(BaseModel):
    """Token response model."""
    access_token: str
    token_type: str
    refresh_token: Optional[str] = None


class TokenData(BaseModel):
    """Token payload data."""
    username: Optional[str] = None
    user_id: Optional[str] = None
    exp: Optional[datetime] = None


class UserBase(BaseModel):
    """Base user model."""
    username: str
    email: Optional[EmailStr] = None
    disabled: Optional[bool] = False


class UserCreate(UserBase):
    """User creation model."""
    password: str


class User(UserBase):
    """User model for API responses."""
    user_id: str

    class Config:
        from_attributes = True


class UserInDB(User):
    """User model stored in DB (with hashed password)."""
    hashed_password: str
