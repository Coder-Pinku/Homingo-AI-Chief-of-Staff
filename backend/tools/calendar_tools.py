from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database.models import Event


def find_conflicts(db: Session, user_id: int, start: datetime, end: datetime) -> list[Event]:
    return db.query(Event).filter(Event.user_id == user_id, Event.start < end, Event.end > start).all()


def create_event(db: Session, user_id: int, title: str, start: datetime, end: datetime, location=None) -> Event:
    e = Event(user_id=user_id, title=title.strip(), start=start, end=end, location=location)
    db.add(e); db.commit(); db.refresh(e)
    return e


def list_events(db: Session, user_id: int, start: datetime | None = None, end: datetime | None = None) -> list[Event]:
    q = db.query(Event).filter_by(user_id=user_id)
    if start: q = q.filter(Event.end >= start)
    if end: q = q.filter(Event.start <= end)
    return q.order_by(Event.start).all()


def suggest_slot(db: Session, user_id: int, start: datetime, minutes: int, day_end_hour=18) -> datetime | None:
    """First free slot at or after `start` on the same day."""
    cur = start
    while cur.hour < day_end_hour:
        if not find_conflicts(db, user_id, cur, cur + timedelta(minutes=minutes)):
            return cur
        cur += timedelta(minutes=30)
    return None


def delete_event(db: Session, user_id: int, event_id: int) -> bool:
    e = db.query(Event).filter_by(id=event_id, user_id=user_id).first()
    if e: db.delete(e); db.commit()
    return bool(e)
