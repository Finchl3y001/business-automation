from fastapi import FastAPI, Depends, status, APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import UserCreate, UserResponse, Membership, OrganizationCreate, OrganizationResponse

router =APIRouter(tags=["Organizations"])


@router.post("/organizations")
def create_organization():
    pass

@router.get("/organizations")
def get_organizations():
    pass