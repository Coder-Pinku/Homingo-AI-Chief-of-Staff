import json
from sqlalchemy.orm import Session
from database.models import Approval, Task
from services import payment_service, email_service
from security.permissions import audit


def create(db: Session, user_id: int, action: str, description: str, payload: dict) -> Approval:
    a = Approval(user_id=user_id, action=action, description=description, payload=json.dumps(payload))
    db.add(a); db.commit(); db.refresh(a)
    audit(db, user_id, "security", f"approval_requested:{action}", description)
    return a


def resolve(db: Session, user_id: int, approval_id: int, approve: bool) -> Approval | None:
    a = db.query(Approval).filter_by(id=approval_id, user_id=user_id, status="pending").first()
    if not a:
        return None
    if not approve:
        a.status, a.result = "rejected", "Rejected by user"
    else:
        p = json.loads(a.payload)
        if a.action == "pay_bill":
            a.result = payment_service.pay_bill(p["payee"], p["amount"])
        elif a.action == "request_refund":
            a.result = payment_service.request_refund(p["merchant"], p["amount"])
        elif a.action == "send_email":
            a.result = email_service.send_email(p["to"], p["subject"], p["body"])
        else:
            a.result = "Approved (no executor registered)"
        a.status = "approved"
        if p.get("task_id"):
            t = db.get(Task, p["task_id"])
            if t: t.status = "done"
    db.commit(); db.refresh(a)
    audit(db, user_id, "security", f"approval_{a.status}:{a.action}", a.result or "")
    return a
