from datetime import datetime
from sqlalchemy.orm import Session
from database.models import Task

PRIORITY_WEIGHT = {"high": 3, "medium": 2, "low": 1}


def create_task(db: Session, user_id: int, title: str, due=None, priority="medium",
                kind="task", amount=None, source="user") -> Task:
    t = Task(user_id=user_id, title=title.strip(), due=due, priority=priority, kind=kind, amount=amount, source=source)
    db.add(t); db.commit(); db.refresh(t)
    return t


def list_tasks(db: Session, user_id: int, include_done=False) -> list[Task]:
    q = db.query(Task).filter_by(user_id=user_id)
    if not include_done:
        q = q.filter(Task.status != "done")
    return prioritize(q.all())


def urgency_score(t: Task, now=None) -> float:
    now = now or datetime.now()
    score = PRIORITY_WEIGHT.get(t.priority, 2) * 10
    if t.due:
        hours = (t.due - now).total_seconds() / 3600
        score += 40 if hours < 0 else 30 if hours < 24 else 15 if hours < 72 else 5
    if t.kind == "bill": score += 10
    return score


def prioritize(tasks: list[Task]) -> list[Task]:
    return sorted(tasks, key=urgency_score, reverse=True)


def set_status(db: Session, user_id: int, task_id: int, status: str) -> Task | None:
    t = db.query(Task).filter_by(id=task_id, user_id=user_id).first()
    if t:
        t.status = status; db.commit(); db.refresh(t)
    return t


def find_by_text(db: Session, user_id: int, text: str) -> Task | None:
    text = text.lower()
    for t in db.query(Task).filter_by(user_id=user_id).filter(Task.status != "done").all():
        if t.title.lower() in text or any(w in t.title.lower() for w in text.split() if len(w) > 4):
            return t
    return None


def delete_task(db: Session, user_id: int, task_id: int) -> bool:
    t = db.query(Task).filter_by(id=task_id, user_id=user_id).first()
    if t: db.delete(t); db.commit()
    return bool(t)
