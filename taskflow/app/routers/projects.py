from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.security import get_current_user

router = APIRouter(prefix="/api/projects", tags=["Projects"])


def get_own_project(project_id: int, db: Session, user: models.User) -> models.Project:
    project = (
        db.query(models.Project)
        .filter(models.Project.id == project_id, models.Project.owner_id == user.id)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("", response_model=List[schemas.ProjectOut])
def list_projects(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    return db.query(models.Project).filter(models.Project.owner_id == user.id).order_by(models.Project.name).all()


@router.post("", response_model=schemas.ProjectOut, status_code=201)
def create_project(data: schemas.ProjectCreate, db: Session = Depends(get_db),
                   user: models.User = Depends(get_current_user)):
    project = models.Project(**data.model_dump(), owner_id=user.id)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.patch("/{project_id}", response_model=schemas.ProjectOut)
def update_project(project_id: int, data: schemas.ProjectUpdate, db: Session = Depends(get_db),
                   user: models.User = Depends(get_current_user)):
    project = get_own_project(project_id, db, user)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(project, key, value)
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db),
                   user: models.User = Depends(get_current_user)):
    project = get_own_project(project_id, db, user)
    # Keep the tasks, just remove them from this project
    db.query(models.Task).filter(models.Task.project_id == project.id).update({"project_id": None})
    db.delete(project)
    db.commit()
    return {"message": "Project deleted"}
