from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

Status = Literal["active", "completed"]
Priority = Literal["low", "medium", "high", "urgent"]

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    status: Status = "active"
    priority: Priority = "medium"

class TaskUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    status: Status = "active"
    priority: Priority = "medium"

class TaskOut(BaseModel):
    id: int
    title: str
    description: str | None
    status: Status
    priority: Priority
    created_by: int
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}

class TaskStats(BaseModel):
    total: int
    active: int
    completed: int
