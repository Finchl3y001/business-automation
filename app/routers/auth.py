from typing import Annotated

import jwt
from sqlalchemy import update
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status, BackgroundTasks, Request
from fastapi.exceptions import RequestValidationError
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from datetime import datetime, timedelta, UTC

#--Rate limiting setup--
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from ..core.config import Settings, get_settings
from ..core.security import (
        create_access_token,
        create_refresh_token,
        hash_password,
        verify_password,
        generate_reset_token,
        hash_token
)
from ..database import sync_session
from ..models import (
    User,
    PasswordResetToken,
    EmailVerificationToken,
)
from ..schemas import ResetPasswordSchema, TokenResponse, UserCreate, UserResponse
from ..services.email_utils import send_reset_email_task, send_verification_email_task

# For testing locally, the default in-memory storage works fine. 
# When deploying to production (e.g., behind multiple server instances or containers), change your initializer to point to Redis so your rate limits sync globally across all running instances
#limiter = Limiter(key_func=get_remote_address, storage_uri="redis://localhost:6379")
limiter = Limiter(key_func=get_remote_address)

router = APIRouter(tags=["Authentication"])


@router.post("/register", response_model=UserResponse)
@limiter.limit("5/minute")  # Limit registration attempts to protect against spam bots
def register_user(
    request: Request,
    user: UserCreate,
    background_tasks: BackgroundTasks,
    settings: Annotated[Settings, Depends(get_settings)],
    session: Session = Depends(sync_session)):
        statement = select(User).where((User.email == user.email) | (User.username == user.username))
        existing_user = session.exec(statement).first()

        if existing_user:
            field = "email" if existing_user.email == user.email else "username"
            value = user.email if field == "email" else user.username

            raise RequestValidationError([
                {
                    "loc" : ("body", field),
                    "msg" : f"The {field} '{value}' is already taken",
                    "type": "value_error.already_exists"
                }
            ])
        db_user = User.model_validate(user)
        db_user.password = hash_password(user.password)
        db_user.is_active = True
        db_user.is_verified = False

        session.add(db_user)
        session.commit()
        session.refresh(db_user)

        raw_token, token_hash = generate_reset_token()
        expires_at = datetime.now(UTC) + timedelta(days=1)
        verification_entry = EmailVerificationToken(
            user_id=db_user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        session.add(verification_entry)
        session.commit()

        verification_link = f"{settings.VERIFY_EMAIL_URL}?token={raw_token}"
        background_tasks.add_task(send_verification_email_task, db_user.email, verification_link, settings)

        return db_user


@router.post("/login", response_model = TokenResponse)
@limiter.limit("5/minute")  # Limit login requests to block brute-force attacks
def login(
    request: Request,# Slowapi requires the request parameter to be present
    response: Response, 
    settings: Annotated[Settings, Depends(get_settings)],
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()], 
    session: Session = Depends(sync_session) ):
    
    credentials_exception = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail = "Incorrect username or password",
        headers = {"WWW-Authenticate": "Bearer"}
    )
    user = session.exec(select(User).where(User.username == form_data.username)).first()
    if not user:
        raise credentials_exception
    
    valid_pass = verify_password(form_data.password, user.password)
    if not valid_pass:
        raise credentials_exception

    # Safe Deactivation Check: Block deactivated accounts instantly
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been deactivated. Please contact support."
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email address before logging in."
        )


    user_data = {"sub": user.username}

    access_token = create_access_token(user_data, settings)
    refresh_token = create_refresh_token(user_data, settings)

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,        # Prevents JavaScript from reading the cookie (protects against XSS)
        secure=True,          # Ensures the cookie is only sent over HTTPS
        samesite="lax",       # Protects against CSRF attacks
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60, # Expire time in seconds
    )

    return {
        "access_token" : access_token,
        "token_type" : "bearer"
    }


@router.post("/token/refresh")
def refresh_access_token(settings: Annotated[Settings, Depends(get_settings)], session: Session = Depends(sync_session), refresh_token: str = Cookie(None)) -> dict[str, str]:
    """
    Refresh endpoint.
    Extracts the refresh token from the secure cookie, validates it,
    and returns a brand-new short-lived access token.
    """
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token missing from cookies"
        )
        
    try:
        payload = jwt.decode(refresh_token, settings.REFRESH_SECRET_KEY.get_secret_value(), algorithms=[settings.ALGORITHM])

        if payload.get("type") != 'refresh':
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Invalid token type"
            )

        username = payload.get("sub")

        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Invalid token payload"
            )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired. Please log in again."
        )

    user = session.exec(select(User).where(User.username == username)).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated. Token refresh denied."
        )        

    new_access_token = create_access_token(data={"sub": username}, settings=settings)
    
    return {"access_token": new_access_token, "token_type": "bearer"}

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(
        key = "refresh_token",
        path =  "/",
        httponly=True,
        secure=True,
        samesite="lax",  
    )

    return {"Message": "Logged out successfully!"}

@router.get("/verify-email")
@limiter.limit("5/minute")
def verify_email(
    request: Request,
    token: str,
    session: Session = Depends(sync_session),
):
    incoming_hash = hash_token(token)
    statement = select(EmailVerificationToken).where(EmailVerificationToken.token_hash == incoming_hash)
    token_record = session.exec(statement).first()

    if not token_record or token_record.used:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired verification token.")

    if datetime.now(UTC) > token_record.expires_at.replace(tzinfo=UTC):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired verification token.")

    user = session.get(User, token_record.user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    user.is_verified = True
    token_record.used = True

    session.exec(update(EmailVerificationToken).where(EmailVerificationToken.user_id == user.id).values(used=True))
    session.add(user)
    session.add(token_record)
    session.commit()

    return {"message": "Email verified successfully."}


@router.post("/password-reset/request")
@limiter.limit("3/hour") # Restrict password reset spamming
def request_password_reset(
    request: Request,
    email: str, 
    background_tasks: BackgroundTasks, 
    settings: Annotated[Settings, Depends(get_settings)],
    session: Session = Depends(sync_session)
):
    user = session.exec(select(User).where(User.email == email)).first()
    
    # Generic message prevents user enumeration attacks
    generic_response = {"message": "If the email exists, a reset link has been sent."}
    
    if not user or not user.is_active:
        return generic_response
    
    raw_token, token_hash = generate_reset_token()
    expires_at = datetime.now(UTC) + timedelta(minutes=15)

    reset_entry = PasswordResetToken(user_id=user.id, token_hash=token_hash, expires_at=expires_at)
    session.add(reset_entry)
    session.commit()

    reset_link = f"https://yourfrontend.com{raw_token}"

    # 2. Add the email function to FastAPI's background runner queue
    #    Pass the function name first, followed by its required arguments
    background_tasks.add_task(send_reset_email_task, email, reset_link, settings)

    # 3. The API responds instantly. The user doesn't wait for SMTP network delays.
    return {"message": "If the email exists, a reset link has been sent."}


@router.post("/password-reset/confirm")
@limiter.limit("5/minute")
def confirm_password_reset(
    request: Request,
    data: ResetPasswordSchema, 
    session: Session = Depends(sync_session)):
    # 1. Hash the incoming token to match it against our database records
    incoming_hash = hash_token(data.token)
    
    # 2. Query the token record
    statement = select(PasswordResetToken).where(PasswordResetToken.token_hash == incoming_hash)
    token_record = session.exec(statement).first()

    # 3. Validation: Check if it exists, is expired, or was already used
    if not token_record or token_record.used:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token.")
        
    if datetime.now(UTC) > token_record.expires_at.replace(tzinfo=UTC):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token.")

    # 4. Get the user and update the password
    user = session.get(User, token_record.user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Cannot reset password for a deactivated account."
        )

    user.password = hash_password(data.new_password)  # Using your hash_password utility
    
    # 5. Enforce SINGLE-USE behavior (Mark token as used)
    token_record.used = True
    
    # Safely clears out other active links requested by this specific user
    session.exec(update(PasswordResetToken).where(PasswordResetToken.user_id == user.id).values(used=True))

    session.add(user)
    session.add(token_record)
    session.commit()

    return {"message": "Password has been successfully reset."}

@router.post("/deactivate")
def deactivate_account(
    response: Response,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()], 
    session: Session = Depends(sync_session)
    ):
    """Safely deactivates an account. Requires verification of user credentials before taking action."""

    user = session.exec(select(User).where(User.username == form_data.username))

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid credentials. Cannot deactivate account")

    if not user.is_active:
        return {"message": "Account is already inactive"}

    #Flip active status flag
    user.is_active = False
    session.add(user)
    session.commit()

    response.delete_cookie(
        key="refresh_token",
        path="/",
        httponly=True,
        secure=True,
        samesite="lax",        
    )

    return {"message": "Account successfully deactivated. All active sessions terminated"}