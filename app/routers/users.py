from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from ..core.security import (
    oauth2_scheme,
)
from ..database import async_session
from ..models import User
from ..schemas import UserResponse

router = APIRouter(tags=["Users"])

@router.get("/users", response_model=list[UserResponse])
async def get_users(token: Annotated[str, Depends(oauth2_scheme)], session : AsyncSession = Depends(async_session)):
    statement = select(User)
    results = await session.execute(statement)
    user_results = results.scalars().all()
    
    return user_results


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