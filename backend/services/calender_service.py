from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from tools import calendar_tools


def day_bounds(day: datetime):
    s = day.replace(hour=0, minute=0, second=0, microsecond=0)
    return s, s + timedelta(days=1)


def events_today(db: Session, user_id: int):
    s, e = day_bounds(datetime.now())
    return calendar_tools.list_events(db, user_id, s, e)
