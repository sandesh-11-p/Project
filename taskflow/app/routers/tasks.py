from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.security import get_current_user

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


def get_own_task(task_id: int, db: Session, user: models.User) -> models.Task:
    task = (
        db.query(models.Task)
        .filter(models.Task.id == task_id, models.Task.owner_id == user.id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


def check_project(project_id: Optional[int], db: Session, user: models.User):
    if project_id is None:
        return
    exists = (
        db.query(models.Project)
        .filter(models.Project.id == project_id, models.Project.owner_id == user.id)
        .first()
    )
    if not exists:
        raise HTTPException(status_code=400, detail="That project does not exist")


@router.get("/stats")
def stats(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    rows = (
        db.query(models.Task.status, func.count(models.Task.id))
        .filter(models.Task.owner_id == user.id)
        .group_by(models.Task.status)
        .all()
    )
    counts = {"todo": 0, "in_progress": 0, "done": 0}
    counts.update(dict(rows))
    overdue = (
        db.query(func.count(models.Task.id))
        .filter(models.Task.owner_id == user.id, models.Task.status != "done",
                models.Task.due_date < date.today())
        .scalar()
    )
    return {**counts, "total": sum(counts.values()), "overdue": overdue}


@router.get("", response_model=List[schemas.TaskOut])
def list_tasks(
    q: Optional[str] = None,
    status: Optional[schemas.Status] = None,
    priority: Optional[schemas.Priority] = None,
    project_id: Optional[int] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=500),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    query = db.query(models.Task).filter(models.Task.owner_id == user.id)
    if q:
        query = query.filter(models.Task.title.ilike(f"%{q}%"))
    if status:
        query = query.filter(models.Task.status == status)
    if priority:
        query = query.filter(models.Task.priority == priority)
    if project_id:
        query = query.filter(models.Task.project_id == project_id)
    # Tasks with a due date first (soonest on top), then newest
    return (
        query.order_by(models.Task.due_date.is_(None), models.Task.due_date, models.Task.id.desc())
        .offset(skip).limit(limit).all()
    )


@router.post("", response_model=schemas.TaskOut, status_code=201)
def create_task(data: schemas.TaskCreate, db: Session = Depends(get_db),
                user: models.User = Depends(get_current_user)):
    check_project(data.project_id, db, user)
    task = models.Task(**data.model_dump(), owner_id=user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/{task_id}", response_model=schemas.TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    return get_own_task(task_id, db, user)


@router.patch("/{task_id}", response_model=schemas.TaskOut)
def update_task(task_id: int, data: schemas.TaskUpdate, db: Session = Depends(get_db),
                user: models.User = Depends(get_current_user)):
    task = get_own_task(task_id, db, user)
    changes = data.model_dump(exclude_unset=True)
    if "project_id" in changes:
        check_project(changes["project_id"], db, user)
    for key, value in changes.items():
        setattr(task, key, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    task = get_own_task(task_id, db, user)
    db.delete(task)
    db.commit()
    return {"message": "Task deleted"}
