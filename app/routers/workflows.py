from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from ..database import sync_session
from app.models import Workflow
from app.schemas import WorkflowCreate, WorkflowUpdate

router = APIRouter()

@router.post("/workflows/", response_model=Workflow)
def create_workflow(workflow: WorkflowCreate, session: Session = Depends(sync_session)):
    db_workflow = Workflow(**workflow.model_dump())
    session.add(db_workflow)
    session.commit()
    session.refresh(db_workflow)
    return db_workflow

@router.get("/workflows/{workflow_id}", response_model=Workflow)
def read_workflow(workflow_id: int, session: Session = Depends(sync_session)):
    db_workflow = session.exec(Workflow).filter(Workflow.id == workflow_id).first()
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return db_workflow

@router.put("/workflows/{workflow_id}", response_model=Workflow)
def update_workflow(workflow_id: int, workflow: WorkflowUpdate, session: Session = Depends(sync_session)):
    db_workflow = session.exec(Workflow).filter(Workflow.id == workflow_id).first()
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    for key, value in workflow.model_dump(exclude_unset=True).items():
        setattr(db_workflow, key, value)
    session.commit()
    session.refresh(db_workflow)
    return db_workflow

@router.delete("/workflows/{workflow_id}", response_model=Workflow)
def delete_workflow(workflow_id: int, session: Session = Depends(sync_session)):
    db_workflow = session.exec(Workflow).filter(Workflow.id == workflow_id).first()
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    session.delete(db_workflow)
    session.commit()
    return db_workflow