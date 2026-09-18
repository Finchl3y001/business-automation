from fastapi import FastAPI, Depends, status, APIRouter
from sqlmodel import SQLModel, Session, select
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import UserCreate, UserResponse, Membership, OrganizationCreate, OrganizationResponse, User
from ..database import sync_session, async_session
from pwdlib import PasswordHash
import jwt
from jwt.exceptions import InvalidTokenError
from fastapi.exceptions import RequestValidationError, ResponseValidationError
from sqlalchemy.exc import IntegrityError

pass_hash = PasswordHash.recommended()

def hash_password(password: str):
    return pass_hash.hash(password)

def verify_password(plain_pwd: str, hashed_pwd: str):
    return pass_hash.verify(plain_pwd, hashed_pwd)

router =APIRouter(tags=["Users"], prefix="/users")


@router.post("", response_model=UserResponse)
def create_user(user: UserCreate, session: Session = Depends(sync_session)):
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
        
        #Method 2 
        #user_data = user.model_dump(exclude={"password"})
        #db_user = User(**user_data)
        #db_user.password = hash_password(user.password)

        session.add(db_user)
        session.commit()
        session.refresh(db_user)

        return db_user

@router.get("", response_model=list[UserResponse])
async def get_users(session : AsyncSession = Depends(async_session)):
    statement = select(User)
    results = await session.execute(statement)
    user_results = results.scalars().all()
    
    return user_results

# add the password hashing
# check for the uniqueness of username and email

'''
#The issue with this code block is that it causes missing IDs
when the rollback happens since the 'try' block had already executed
try:
    db_user = User.model_validate(user)
    db_user.password = hash_password(user.password)
    
    #Method 2 
    #user_data = user.model_dump(exclude={"password"})
    #db_user = User(**user_data)
    #db_user.password = hash_password(user.password)

    session.add(db_user)
    session.commit()
    session.refresh(db_user)

    return db_user

except IntegrityError as error:
    session.rollback()  # Clear the failed transaction state
    
    error_msg = str(error.orig)
    field = "email" if "email" in error_msg.lower() else "username"
    value = user.email if field == "email" else user.username
    
    raise RequestValidationError([
        {
            "loc": ("body", field),
            "msg": f"The {field} '{value}' is already taken.",
            "type": "value_error.already_exists"
        }
    ])
'''