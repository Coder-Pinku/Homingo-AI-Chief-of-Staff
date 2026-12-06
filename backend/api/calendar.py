from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import User
from security.authentication import get_current_user
from agents.calendar_agent import CalendarAgent
from tools import calendar_tools

router = APIRouter(prefix="/api/calendar", tags=["calendar"])


class EventIn(BaseModel):
    title: str
    start: datetime
    duration_minutes: int = 60
    location: str | None = None


def ser(e):
    return {"id": e.id, "title": e.title, "start": e.start.isoformat(), "end": e.end.isoformat(), "location": e.location}


@router.get("")
def list_(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    now = datetime.now() - timedelta(hours=12)
    return [ser(e) for e in calendar_tools.list_events(db, user.id, now, now + timedelta(days=14))]


@router.post("")
def create(body: EventIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    res = CalendarAgent(db, user.id).schedule(body.title, body.start, body.duration_minutes, body.location)
    return res


@router.delete("/{event_id}")
def delete(event_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not calendar_tools.delete_event(db, user.id, event_id): raise HTTPException(404, "Event not found")
    return {"ok": True}
