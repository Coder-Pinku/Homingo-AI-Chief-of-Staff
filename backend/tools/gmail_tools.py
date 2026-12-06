"""Inbox access. Ships with a demo inbox so the project runs without Google credentials.

To connect real Gmail: implement `fetch_from_gmail` with google-api-python-client
(scope gmail.readonly), return dicts shaped like DEMO_EMAILS, and call it from sync_inbox().
"""
import json
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database.models import Email

DEMO_EMAILS = [
    {"sender": "billing@city-power.example", "subject": "Electricity bill due Friday",
     "body": "Hi, your electricity bill of $84.50 is due this Friday. Please pay by Friday to avoid a late fee of $15."},
    {"sender": "boss@acme.example", "subject": "URGENT: Q3 report needed",
     "body": "Hi, I need the Q3 report by tomorrow 5pm. Please send me the draft today and book a 30 min review tomorrow at 3pm."},
    {"sender": "school@oakridge.example", "subject": "Parent-teacher meeting",
     "body": "Dear parent, the parent-teacher meeting is on Thursday at 4pm. Please confirm your attendance by Wednesday."},
    {"sender": "deals@shop.example", "subject": "50% off sale this weekend!",
     "body": "Don't miss our biggest sale of the year. Unsubscribe any time."},
    {"sender": "support@airline.example", "subject": "Refund approved: flight cancellation",
     "body": "Your refund of $220.00 for the cancelled flight has been approved. Please submit the refund form within 7 days."},
]


def fetch_from_gmail(user_id: int) -> list[dict]:
    raise NotImplementedError("Connect Gmail API here")


def sync_inbox(db: Session, user_id: int) -> int:
    """Load emails (demo data for now). Skips ones already stored."""
    try:
        incoming = fetch_from_gmail(user_id)
    except NotImplementedError:
        incoming = DEMO_EMAILS
    existing = {e.subject for e in db.query(Email).filter_by(user_id=user_id).all()}
    added = 0
    for i, m in enumerate(incoming):
        if m["subject"] in existing:
            continue
        db.add(Email(user_id=user_id, sender=m["sender"], subject=m["subject"], body=m["body"],
                     received_at=datetime.utcnow() - timedelta(hours=i * 3)))
        added += 1
    db.commit()
    return added


def list_emails(db: Session, user_id: int) -> list[Email]:
    return db.query(Email).filter_by(user_id=user_id).order_by(Email.received_at.desc()).all()


def save_analysis(db: Session, email: Email, summary: str, priority: str, items: list[str]):
    email.summary, email.priority, email.action_items = summary, priority, json.dumps(items)
    db.commit()
    return email
