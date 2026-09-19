from fastapi import FastAPI, Depends, status, APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import OrganizationCreate, OrganizationResponse, Organization
from ..database import sync_session, async_session
from sqlmodel import select, Session
from fastapi.exceptions import RequestValidationError
from datetime import datetime, timezone

router =APIRouter(tags=["Admin"])

@router.delete("/organizations")
def delete_org(org_name, session: Session = Depends(sync_session)):
    statement = select(Organization).where(Organization.name == org_name)
    existing_org = session.exec(statement).first()

    if existing_org:
        session.delete(existing_org)
        session.commit()

        return {"Message": "Organization successfully deleted"} 
    return {"Message": "Organization doesn't exist in db"}


#Implement an endpoint where the admin can assign admin privileges to org's users