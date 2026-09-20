import jwt
from jwt.exceptions import InvalidTokenError
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi import Depends, HTTPException, status
from sqlmodel import select, Session
from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone

from ..database import sync_session
from ..routers import users
from ..models import User

#openssl rand -hex 32
SECRET_KEY = "63247bc8d52eb5aef95d3839238f1048aa16269dcf2b96ee8e2bd9c35c3fa471"
REFRESH_SECRET_KEY = "52b300e7f1e60b0cd361a6deb89f1cdbe737a07d753ed73cdfa26292eb4ea595"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7  


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

pass_hash = PasswordHash.recommended()

def hash_password(password: str):
    return pass_hash.hash(password)

def verify_password(plain_pwd: str, hashed_pwd: str):
    return pass_hash.verify(plain_pwd, hashed_pwd)


def create_access_token(data: dict):
    to_encode = data.copy()
    #expire = datetime.utcnow() + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})

    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})

    return jwt.encode(to_encode, REFRESH_SECRET_KEY, algorithm=ALGORITHM)


#eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzdHJpbmciLCJleHAiOjE3ODk4OTYzODB9.kCZ2sv9Toj0gzfFUSNtakPKLr9699Sd1UWhj71A-S5w
#eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzdHJpbmciLCJleHAiOjE3ODk4OTY5MTksInR5cGUiOiJhY2Nlc3MifQ.mxxsqJt7mFHjGqAzoo7x6KpNq7TZmJIXQWZBNdy6-yM

#refresh_token
#eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzdHJpbmciLCJleHAiOjE3OTA1MDM4NjYsInR5cGUiOiJyZWZyZXNoIn0.nL4tZVRoaW7jJztiF1HbF0WorW9L8bJShNUMyhwDn4Y
#access_token
#eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzdHJpbmciLCJleHAiOjE3ODk5MDA4OTMsInR5cGUiOiJhY2Nlc3MifQ.39N3cV6J7RteQ5PjKQccw4516YOR4hHuiR7-mPSaSQ4