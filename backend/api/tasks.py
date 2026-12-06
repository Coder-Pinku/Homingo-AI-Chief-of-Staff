from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import User
from security.authentication import get_current_user
from tools import task_tools

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


class TaskIn(BaseModel):
    title: str
    due: datetime | None = None
    priority: str = "medium"


def ser(t):
    return {"id": t.id, "title": t.title, "due": t.due.isoformat() if t.due else None, "priority": t.priority,
            "status": t.status, "kind": t.kind, "amount": t.amount, "source": t.source}


@router.get("")
def list_(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [ser(t) for t in task_tools.list_tasks(db, user.id)]


@router.post("")
def create(body: TaskIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ser(task_tools.create_task(db, user.id, body.title, body.due, body.priority))


@router.patch("/{task_id}/status")
def status(task_id: int, s: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = task_tools.set_status(db, user.id, task_id, s)
    if not t: raise HTTPException(404, "Task not found")
    return ser(t)


@router.delete("/{task_id}")
def delete(task_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not task_tools.delete_task(db, user.id, task_id): raise HTTPException(404, "Task not found")
    return {"ok": True}
