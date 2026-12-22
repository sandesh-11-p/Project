from datetime import date, datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field

Status = Literal["todo", "in_progress", "done"]
Priority = Literal["low", "medium", "high"]


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=100)


class UserLogin(BaseModel):
    username: str = Field(max_length=50)
    password: str = Field(max_length=100)


class UserOut(BaseModel):
    id: int
    username: str
    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    color: str = Field(default="#0f766e", pattern=r"^#[0-9a-fA-F]{6}$")


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    color: Optional[str] = Field(default=None, pattern=r"^#[0-9a-fA-F]{6}$")


class ProjectOut(ProjectCreate):
    id: int
    model_config = {"from_attributes": True}


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=1000)
    status: Status = "todo"
    priority: Priority = "medium"
    due_date: Optional[date] = None
    project_id: Optional[int] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    status: Optional[Status] = None
    priority: Optional[Priority] = None
    due_date: Optional[date] = None
    project_id: Optional[int] = None


class TaskOut(BaseModel):
    id: int
    title: str
    description: str
    status: Status
    priority: Priority
    due_date: Optional[date]
    project_id: Optional[int]
    created_at: datetime
    model_config = {"from_attributes": True}
