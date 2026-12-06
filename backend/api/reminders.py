from datetime import datetime
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import User
from security.authentication import get_current_user
from tools import reminder_tools
from services import notification_service

router = APIRouter(prefix="/api/reminders", tags=["reminders"])


class ReminderIn(BaseModel):
    text: str
    remind_at: datetime


@router.get("")
def list_(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [{"id": r.id, "text": r.text, "remind_at": r.remind_at.isoformat()} for r in reminder_tools.list_reminders(db, user.id)]


@router.post("")
def create(body: ReminderIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = reminder_tools.create_reminder(db, user.id, body.text, body.remind_at)
    return {"id": r.id}


@router.get("/due")
def due(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return notification_service.collect_due(db, user.id)
