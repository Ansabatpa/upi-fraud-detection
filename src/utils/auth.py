from datetime import datetime, timedelta
from typing import Optional
import secrets
import hashlib

# Simple in-memory user store
USERS = {
    "admin": {
        "username": "admin",
        "password_hash": hashlib.sha256("admin123".encode()).hexdigest(),
        "role": "admin",
        "disabled": False
    },
    "analyst": {
        "username": "analyst",
        "password_hash": hashlib.sha256("analyst123".encode()).hexdigest(),
        "role": "analyst",
        "disabled": False
    }
}

# Simple token store
TOKENS = {}

def hash_password(password: str) -> str:
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return hash_password(plain_password) == hashed_password

def authenticate_user(username: str, password: str):
    """Authenticate user with username and password"""
    user = USERS.get(username)
    if not user:
        return False
    
    if verify_password(password, user["password_hash"]):
        return user
    
    return False

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create access token"""
    token = secrets.token_urlsafe(32)
    username = data.get("sub")
    
    TOKENS[token] = {
        'username': username,
        'created_at': datetime.utcnow(),
        'expires_at': datetime.utcnow() + (expires_delta or timedelta(hours=24))
    }
    
    return token

def verify_token(token: str):
    """Verify access token"""
    token_data = TOKENS.get(token)
    
    if not token_data:
        return None
    
    if token_data['expires_at'] < datetime.utcnow():
        # Token expired
        del TOKENS[token]
        return None
    
    return USERS.get(token_data['username'])

def get_current_user(token: str):
    """Get current user from token"""
    return verify_token(token)

# Token expire time
ACCESS_TOKEN_EXPIRE_MINUTES = 30
