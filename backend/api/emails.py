import json
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import User, Email
from security.authentication import get_current_user
from agents.email_agent import EmailAgent
from services import approval_service

router = APIRouter(prefix="/api/emails", tags=["emails"])


def ser(e: Email):
    return {"id": e.id, "sender": e.sender, "subject": e.subject, "body": e.body, "summary": e.summary,
            "priority": e.priority, "action_items": json.loads(e.action_items or "[]"), "draft_reply": e.draft_reply}


@router.get("")
def list_(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [ser(e) for e in EmailAgent(db, user.id).analyze_all()]


@router.post("/{email_id}/draft")
def draft(email_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    d = EmailAgent(db, user.id).draft_reply(email_id)
    if d is None: raise HTTPException(404, "Email not found")
    return {"draft": d}


class SendIn(BaseModel):
    body: str


@router.post("/{email_id}/send")
def send(email_id: int, data: SendIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Sending is never automatic: it creates an approval the user must confirm."""
    e = db.query(Email).filter_by(id=email_id, user_id=user.id).first()
    if not e: raise HTTPException(404, "Email not found")
    a = approval_service.create(db, user.id, "send_email", f"Send reply to {e.sender}: “{e.subject}”",
                                {"to": e.sender, "subject": f"Re: {e.subject}", "body": data.body})
    return {"approval_id": a.id, "status": "pending"}
