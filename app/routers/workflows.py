from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import sync_session, async_session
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

@router.get("/workflows/", response_model=list[Workflow])
def read_workflows(session: AsyncSession = Depends(async_session)):
    statement = session.select(Workflow)
    #statement = select(Workflow)
    result = session.execute(statement)
    workflows = result.scalars().all()
    return workflows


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

@router.post("/workflows/{workflow_id}/activate", response_model=Workflow)
def activate_workflow(workflow_id: int, session: Session = Depends(sync_session)):
    db_workflow = session.exec(Workflow).filter(Workflow.id == workflow_id).first()
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    db_workflow.is_active = True
    session.commit()
    session.refresh(db_workflow)
    return db_workflow

@router.post("/workflows/{workflow_id}/deactivate", response_model=Workflow)
def deactivate_workflow(workflow_id: int, session: Session = Depends(sync_session)):
    db_workflow = session.exec(Workflow).filter(Workflow.id == workflow_id).first()
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    db_workflow.is_active = False
    session.commit()
    session.refresh(db_workflow)
    return db_workflow

@router.get("/workflows/active", response_model=list[Workflow])
def read_active_workflows(session: AsyncSession = Depends(async_session)):
    statement = session.select(Workflow).where(Workflow.is_active == True)
    result = session.execute(statement)
    active_workflows = result.scalars().all()
    return active_workflows

@router.get("/workflows/{workflow_id}/test", response_model=Workflow)
def test_workflow(workflow_id: int, session: AsyncSession = Depends(async_session)):
    statement = session.select(Workflow).where(Workflow.id == workflow_id)
    result = session.execute(statement)
    db_workflow = result.scalar()
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return db_workflow

@router.get("/workflows/{workflow_id}/run", response_model=Workflow)
def run_workflow(workflow_id: int, session: AsyncSession = Depends(async_session)):
    statement = session.select(Workflow).where(Workflow.id == workflow_id)
    result = session.execute(statement)
    db_workflow = result.scalar()
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    # Implement the logic to run the workflow(later)
    return db_workflow