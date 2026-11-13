from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import sync_session, async_session
from app.models import Workflow
from app.schemas import WorkflowCreate, WorkflowUpdate

router = APIRouter(prefix="/workflows", tags=["workflows"])

@router.post("/", response_model=Workflow)
def create_workflow(workflow: WorkflowCreate, session: Session = Depends(sync_session)):
    db_workflow = Workflow(**workflow.model_dump())
    session.add(db_workflow)
    session.commit()
    session.refresh(db_workflow)
    return db_workflow

@router.get("/", response_model=list[Workflow])
async def read_workflows(session: AsyncSession = Depends(async_session)):
    statement = select(Workflow)
    result = await session.execute(statement)
    workflows = result.scalars().all()
    return workflows

@router.get("/active", response_model=list[Workflow])
async def read_active_workflows(session: AsyncSession = Depends(async_session)):
    statement = select(Workflow).where(Workflow.is_active == True)
    result =await session.execute(statement)
    active_workflows = result.scalars().all()
    return active_workflows

@router.get("/{workflow_id}", response_model=Workflow)
def read_workflow(workflow_id: int, session: Session = Depends(sync_session)):
    db_workflow = session.get(Workflow, workflow_id)
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return db_workflow

@router.put("/{workflow_id}", response_model=Workflow)
def update_workflow(workflow_id: int, workflow: WorkflowUpdate, session: Session = Depends(sync_session)):
    db_workflow = session.get(Workflow, workflow_id)
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    for key, value in workflow.model_dump(exclude_unset=True).items():
        setattr(db_workflow, key, value)
    session.add(db_workflow)
    session.commit()
    session.refresh(db_workflow)
    return db_workflow

@router.delete("/{workflow_id}", response_model=Workflow)
def delete_workflow(workflow_id: int, session: Session = Depends(sync_session)):
    db_workflow = session.get(Workflow, workflow_id)
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    session.delete(db_workflow)
    session.commit()
    return db_workflow

@router.post("/{workflow_id}/activate", response_model=Workflow)
def activate_workflow(workflow_id: int, session: Session = Depends(sync_session)):
    db_workflow = session.get(Workflow, workflow_id)
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    db_workflow.is_active = True
    session.add(db_workflow)
    session.commit()
    session.refresh(db_workflow)
    return db_workflow

@router.post("/{workflow_id}/deactivate", response_model=Workflow)
def deactivate_workflow(workflow_id: int, session: Session = Depends(sync_session)):
    db_workflow = session.get(Workflow, workflow_id)
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    db_workflow.is_active = False
    session.add(db_workflow)
    session.commit()
    session.refresh(db_workflow)
    return db_workflow

@router.get("/{workflow_id}/test", response_model=Workflow)
async def test_workflow(workflow_id: int, session: AsyncSession = Depends(async_session)):
    db_workflow = await session.get(Workflow, workflow_id)
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return db_workflow

@router.get("/{workflow_id}/run", response_model=Workflow)
async def run_workflow(workflow_id: int, session: AsyncSession = Depends(async_session)):
    db_workflow = await session.get(Workflow, workflow_id)
    if db_workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    # Implement the logic to run the workflow(later)
    return db_workflow