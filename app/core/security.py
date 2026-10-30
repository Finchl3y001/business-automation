from datetime import UTC, datetime, timedelta

import jwt
import hashlib
import secrets
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

from .config import Settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

pass_hash = PasswordHash.recommended()

def hash_password(password: str):
    return pass_hash.hash(password)

def verify_password(plain_pwd: str, hashed_pwd: str):
    return pass_hash.verify(plain_pwd, hashed_pwd)


def create_access_token(data: dict, settings: Settings):
    to_encode = data.copy()
    #expire = datetime.utcnow() + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})

    return jwt.encode(to_encode, settings.SECRET_KEY.get_secret_value(), algorithm=settings.ALGORITHM)

def create_refresh_token(data: dict, settings:Settings):
    to_encode = data.copy()
    expire = datetime.now(UTC) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})

    return jwt.encode(to_encode, settings.REFRESH_SECRET_KEY.get_secret_value(), algorithm=settings.ALGORITHM)

def generate_reset_token() -> tuple[str, str]:
    """Generates a raw token to send to the user, and a hash to save in the DB."""
    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    return raw_token, token_hash

# the func is valid and not redundant coz we cannot un-hash / decrypt a hash
def hash_token(raw_token: str) -> str:
    """Hashes the user-provided token to look it up in the database."""
    return hashlib.sha256(raw_token.encode()).hexdigest()

def get_current_user():
    pass