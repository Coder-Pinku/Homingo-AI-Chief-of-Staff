from sqlalchemy.orm import Session
from database.models import Memory


def remember(db: Session, user_id: int, fact: str) -> Memory:
    m = Memory(user_id=user_id, fact=fact.strip())
    db.add(m); db.commit(); db.refresh(m)
    return m


def recall(db: Session, user_id: int, limit: int = 20) -> list[str]:
    rows = db.query(Memory).filter_by(user_id=user_id).order_by(Memory.id.desc()).limit(limit).all()
    return [r.fact for r in rows]
