
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..database import sync_session
from ..models import Membership, Organization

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


@router.delete("/{membership_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_user_from_organization(membership_id: int, session: Session = Depends(sync_session)):
    db_membership = session.get(Membership, membership_id)
    if not db_membership:
        raise HTTPException(status_code=404, detail="Membership record not found")
    
    session.delete(db_membership)
    session.commit()

#Implement an endpoint where the admin can assign admin privileges to org's users