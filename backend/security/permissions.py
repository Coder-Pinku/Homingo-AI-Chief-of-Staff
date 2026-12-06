"""Safety layer: what the agent may do alone, what needs a human, and what data the LLM may see."""
import os, re
from datetime import datetime
from sqlalchemy.orm import Session
from database.models import AuditLog

# auto      -> agent may do it immediately
# approval  -> queued in the Approvals inbox until the user confirms
POLICY = {
    "read_email": "auto",
    "create_task": "auto",
    "create_event": "auto",
    "create_reminder": "auto",
    "draft_reply": "auto",
    "send_email": "approval",
    "pay_bill": "approval",
    "request_refund": "approval",
    "submit_form": "approval",
}


def requires_approval(action: str) -> bool:
    """Unknown actions default to approval (fail closed)."""
    return POLICY.get(action, "approval") == "approval"


_PATTERNS = [
    (re.compile(r"\b(?:\d[ -]?){13,19}\b"), "[CARD]"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[SSN]"),
    (re.compile(r"\b\d{9,12}\b"), "[ACCOUNT]"),
    (re.compile(r"(?i)\b(password|passcode|otp|pin)\b\s*[:=]?\s*\S+"), r"\1: [REDACTED]"),
]


def redact(text: str) -> str:
    """Mask sensitive numbers before any text is sent to a third-party LLM."""
    for pat, repl in _PATTERNS:
        text = pat.sub(repl, text or "")
    return text


def audit(db: Session, user_id: int, agent: str, action: str, detail: str = ""):
    db.add(AuditLog(user_id=user_id, agent=agent, action=action, detail=detail[:500], created_at=datetime.utcnow()))
    db.commit()
