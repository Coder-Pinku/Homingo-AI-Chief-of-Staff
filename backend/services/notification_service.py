"""In-app notifications: the dashboard polls /api/reminders/due. Swap `deliver` for push/SMS/email."""
from sqlalchemy.orm import Session
from tools import reminder_tools


def collect_due(db: Session, user_id: int) -> list[dict]:
    due = reminder_tools.due_reminders(db, user_id)
    out = [{"id": r.id, "text": r.text, "remind_at": r.remind_at.isoformat()} for r in due]
    reminder_tools.mark_sent(db, [r.id for r in due])
    return out
