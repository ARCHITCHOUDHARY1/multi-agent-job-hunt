"""JWT Authentication for the Job Hunt System."""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
import bcrypt
from pydantic import BaseModel
import logging
import hashlib

logger = logging.getLogger(__name__)

# Pydantic models for authentication endpoints

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class LoginRequest(BaseModel):
    username: str
    password: str

class RegisterRequest(BaseModel):
    username: str
    password: str
    email: Optional[str] = None

class RefreshTokenRequest(BaseModel):
    refresh_token: str


def _prehash_password(password: str) -> bytes:
    """Pre-hash password with SHA256 to handle bcrypt's 72-byte limit."""
    return hashlib.sha256(password.encode('utf-8')).digest()

# JWT Configuration
SECRET_KEY = None  # Will be loaded from config
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

# Security scheme
security = HTTPBearer()


class TokenData(BaseModel):
    """Token payload data."""
    username: Optional[str] = None
    user_id: Optional[str] = None
    exp: Optional[datetime] = None


class User(BaseModel):
    """User model for authentication."""
    username: str
    email: Optional[str] = None
    user_id: str
    disabled: bool = False


class UserInDB(User):
    """User model with hashed password."""
    hashed_password: str


# In-memory user storage (replace with database in production)
fake_users_db: Dict[str, UserInDB] = {}


def _init_default_user():
    """Initialize default admin user (lazy initialization)."""
    if "admin" not in fake_users_db:
        fake_users_db["admin"] = UserInDB(
            username="admin",
            email="admin@jobhunt.local",
            user_id="admin-001",
            hashed_password=get_password_hash("admin123"),
            disabled=False
        )


def init_auth(secret_key: str):
    """Initialize authentication with secret key from config."""
    global SECRET_KEY
    SECRET_KEY = secret_key
    
    # Initialize default admin password on first access (lazy initialization)
    # Password will be hashed when first needed
    logger.warning("⚠️  Default admin credentials: username='admin', password='admin123'")
    logger.warning("⚠️  Change admin password immediately after first login!")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    # Pre-hash with SHA256 to handle bcrypt's 72-byte limit
    prehashed = _prehash_password(plain_password)
    return bcrypt.checkpw(prehashed, hashed_password.encode('utf-8'))


def get_password_hash(password: str) -> str:
    """Hash a password."""
    # Pre-hash with SHA256 to handle bcrypt's 72-byte limit
    prehashed = _prehash_password(password)
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(prehashed, salt)
    return hashed.decode('utf-8')


def get_user(username: str) -> Optional[UserInDB]:
    """Get user from database."""
    # Initialize default admin on first access
    if username == "admin" and "admin" not in fake_users_db:
        _init_default_user()
    return fake_users_db.get(username)


def authenticate_user(username: str, password: str) -> Optional[User]:
    """Authenticate a user with username and password."""
    user = get_user(username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token."""
    if SECRET_KEY is None:
        raise RuntimeError("Authentication not initialized. Call init_auth() first.")
    
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any]) -> str:
    """Create JWT refresh token with longer expiration."""
    if SECRET_KEY is None:
        raise RuntimeError("Authentication not initialized. Call init_auth() first.")
    
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str, token_type: str = "access") -> TokenData:
    """Verify and decode JWT token."""
    if SECRET_KEY is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication not initialized"
        )
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Check token type
        if payload.get("type") != token_type:
            raise credentials_exception
        
        username: str = payload.get("sub")
        user_id: str = payload.get("user_id")
        
        if username is None:
            raise credentials_exception
        
        return TokenData(username=username, user_id=user_id)
    
    except JWTError as e:
        logger.error(f"JWT verification failed: {e}")
        raise credentials_exception


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """Get current authenticated user from JWT token."""
    token = credentials.credentials
    token_data = verify_token(token)
    
    user = get_user(username=token_data.username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    if user.disabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )
    
    return user


async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Get current active user (not disabled)."""
    if current_user.disabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user


def register_user(username: str, password: str, email: Optional[str] = None) -> User:
    """Register a new user."""
    if username in fake_users_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    user_id = f"user-{len(fake_users_db) + 1:03d}"
    hashed_password = get_password_hash(password)
    
    new_user = UserInDB(
        username=username,
        email=email,
        user_id=user_id,
        hashed_password=hashed_password,
        disabled=False
    )
    
    fake_users_db[username] = new_user
    
    # Return user without password
    return User(
        username=new_user.username,
        email=new_user.email,
        user_id=new_user.user_id,
        disabled=new_user.disabled
    )


def change_password(username: str, old_password: str, new_password: str) -> bool:
    """Change user password."""
    user = authenticate_user(username, old_password)
    if not user:
        return False
    
    fake_users_db[username].hashed_password = get_password_hash(new_password)
    return True
