from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import User, Approval, AuditLog
from security.authentication import get_current_user
from services import approval_service

router = APIRouter(prefix="/api/approvals", tags=["approvals"])


def ser(a: Approval):
    return {"id": a.id, "action": a.action, "description": a.description, "status": a.status,
            "result": a.result, "created_at": a.created_at.isoformat()}


@router.get("")
def list_(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Approval).filter_by(user_id=user.id).order_by(Approval.id.desc()).limit(20).all()
    return [ser(a) for a in rows]


@router.post("/{approval_id}/{decision}")
def decide(approval_id: int, decision: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if decision not in ("approve", "reject"):
        raise HTTPException(400, "decision must be approve or reject")
    a = approval_service.resolve(db, user.id, approval_id, decision == "approve")
    if not a: raise HTTPException(404, "No pending approval with that id")
    return ser(a)


@router.get("/audit/log")
def audit_log(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(AuditLog).filter_by(user_id=user.id).order_by(AuditLog.id.desc()).limit(30).all()
    return [{"agent": r.agent, "action": r.action, "detail": r.detail, "at": r.created_at.isoformat()} for r in rows]
