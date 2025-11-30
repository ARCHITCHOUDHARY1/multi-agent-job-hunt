"""Authentication API Endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta

from backend.security.auth import (
    authenticate_user,
    create_access_token,
    create_refresh_token,
    get_current_active_user,
    fake_users_db,
    UserInDB,
    get_password_hash
)
from backend.api.schemas.auth import Token, User, UserCreate
from backend.config.settings import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """Login to get access token."""
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.user_id},
        expires_delta=access_token_expires
    )
    
    refresh_token = create_refresh_token(
        data={"sub": user.username, "user_id": user.user_id}
    )
    
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "refresh_token": refresh_token
    }


@router.get("/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    """Get current user profile."""
    return current_user


@router.post("/register", response_model=User)
async def register_user(user: UserCreate):
    """Register a new user (Demo only)."""
    if user.username in fake_users_db:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_password = get_password_hash(user.password)
    new_user = UserInDB(
        username=user.username,
        email=user.email,
        user_id=f"user-{len(fake_users_db) + 1:03d}",
        hashed_password=hashed_password,
        disabled=False
    )
    fake_users_db[user.username] = new_user
    return new_user
