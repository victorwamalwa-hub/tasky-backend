from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.utils.security import get_current_user
from app.models.user import User
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate, TaskOut, TaskStats

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = Task(title=payload.title, description=payload.description, status=payload.status, priority=payload.priority, created_by=current_user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

@router.get("", response_model=list[TaskOut])
def list_tasks(status: str | None = Query(None), search: str | None = Query(None), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Task).filter(Task.created_by == current_user.id)
    if status:
        q = q.filter(Task.status == status)
    if search:
        q = q.filter(Task.title.ilike(f"%{search}%") | Task.description.ilike(f"%{search}%"))
    return q.order_by(Task.created_at.desc()).all()

@router.get("/stats", response_model=TaskStats)
def task_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    total = db.query(Task).filter(Task.created_by == current_user.id).count()
    active = db.query(Task).filter(Task.created_by == current_user.id, Task.status == "active").count()
    completed = db.query(Task).filter(Task.created_by == current_user.id, Task.status == "completed").count()
    return TaskStats(total=total, active=active, completed=completed)

@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(404, "Task not found")
    if task.created_by != current_user.id:
        raise HTTPException(403, "Not your task")
    return task

@router.put("/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(404, "Task not found")
    if task.created_by != current_user.id:
        raise HTTPException(403, "Not your task")
    task.title = payload.title
    task.description = payload.description
    task.status = payload.status
    task.priority = payload.priority
    db.commit()
    db.refresh(task)
    return task

@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(404, "Task not found")
    if task.created_by != current_user.id:
        raise HTTPException(403, "Not your task")
    db.delete(task)
    db.commit()
    return None
