from fastapi import FastAPI, Depends, status, APIRouter
from sqlmodel import SQLModel, Session, select
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import UserCreate, UserResponse, Membership, OrganizationCreate, OrganizationResponse, User
from ..database import sync_session, async_session

router =APIRouter(tags=["users"], prefix="/users")

@router.post("")
def create_user(user: UserCreate, session: Session = Depends(sync_session)):
    db_user = User.model_validate(user)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

@router.get("") #, response_model=UserResponse -- cant get it to work
def get_users(session : Session = Depends(sync_session)):
    user_results = session.exec(select(User)).all()
    return user_results

# add the password hashing

