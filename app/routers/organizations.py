from fastapi import APIRouter, Depends, Header, HTTPException, status
from fastapi.exceptions import RequestValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import Session, select
from typing import Annotated

from ..database import async_session, sync_session
from ..models import Organization, User, Membership
from ..schemas import (
    MemberRole,
    MembershipCreate,
    OrganizationCreate,
    OrganizationResponse,
)
from ..core.security import get_current_user

router =APIRouter(tags=["Organizations"], prefix="/organizations")


@router.post("")
def create_organization(org: OrganizationCreate, 
                        session: Session=Depends(sync_session),
                        current_user: User = Depends(get_current_user)):
    statement = select(Organization).where(Organization.name == org.name)
    existing_org = session.exec(statement).first()

    if existing_org:
        field = "name" 
        value = org.name

        raise RequestValidationError([
            {
                "loc" : ("body", field),
                "msg" : f"The {field} '{value}' is already taken",
                "type": "value_error.already_exists"
            }
        ])

    db_org = Organization.model_validate(org)
    session.add(db_org)
    session.commit()
    session.refresh(db_org)

    membership = MembershipCreate(
        user_id = current_user.id,
        organization_id = db_org.id,
        role = MemberRole.OWNER
    )
    session.add(membership)
    session.commit()

    return db_org

#this should be an admin/superuser functionality
@router.get("", response_model = list[OrganizationResponse])
async def get_organizations(session: AsyncSession = Depends(async_session)):
    statement = select(Organization)
    results = await session.execute(statement)
    org_results = results.scalars().all()

    return org_results

@router.get("/organization")
async def get_active_organization(
    x_organization_id: Annotated[int, Header(...)],
    current_user: User = Depends(get_current_user),
    session: Session = Depends(sync_session)):
    
    statement = select(Membership).where(Membership.user_id == current_user.id, Membership.organization_id == x_organization_id)

    membership = session.exec(statement).first()
    if not membership:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Membership does not exist or you are not authorized to access it ")

    org = session.get(Organization, x_organization_id)
    return org
