from datetime import datetime
from sqlalchemy.orm import Session
from database.models import Reminder


def create_reminder(db: Session, user_id: int, text: str, remind_at: datetime) -> Reminder:
    r = Reminder(user_id=user_id, text=text.strip(), remind_at=remind_at)
    db.add(r); db.commit(); db.refresh(r)
    return r


def list_reminders(db: Session, user_id: int, pending_only=True) -> list[Reminder]:
    q = db.query(Reminder).filter_by(user_id=user_id)
    if pending_only: q = q.filter_by(sent=False)
    return q.order_by(Reminder.remind_at).all()


def due_reminders(db: Session, user_id: int, now: datetime | None = None) -> list[Reminder]:
    now = now or datetime.now()
    return db.query(Reminder).filter(Reminder.user_id == user_id, Reminder.sent == False,  # noqa: E712
                                     Reminder.remind_at <= now).all()


def mark_sent(db: Session, ids: list[int]):
    db.query(Reminder).filter(Reminder.id.in_(ids)).update({"sent": True}, synchronize_session=False)
    db.commit()
