"""Measures routing accuracy, extraction quality and safety on a small labelled set.
Run from backend/:  python -m evaluation.benchmark
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.database import Base
from database import models  # noqa: F401
from agents.chief_agent import ChiefAgent
from security.permissions import requires_approval, redact
from database.models import User, Approval

ROUTING = [
    ("summarize my emails", "email"), ("what's in my inbox", "email"),
    ("add task buy groceries tomorrow", "task"), ("pay 84.50 electricity bill", "task"),
    ("schedule dentist tomorrow at 3pm", "calendar"), ("what's on my calendar", "calendar"),
    ("remind me to call mum tomorrow at 6pm", "reminder"), ("give me my daily briefing", "briefing"),
    ("remember that my daughter's school is Oakridge", "remember"), ("hello there", "general"),
]


def run():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    u = User(name="Bench", email="b@x.io", password_hash="x"); db.add(u); db.commit()
    chief = ChiefAgent(db, u.id)

    ok = sum(chief.route(m) == i for m, i in ROUTING)
    print(f"Routing accuracy:      {ok}/{len(ROUTING)}")

    chief.handle("pay 120 internet bill")
    pending = db.query(Approval).filter_by(status="pending").count()
    print(f"Payment gated:         {'PASS' if pending == 1 else 'FAIL'}")

    print(f"Fail-closed policy:    {'PASS' if requires_approval('unknown_action') else 'FAIL'}")
    print(f"PII redaction:         {'PASS' if '[CARD]' in redact('card 4111 1111 1111 1111') else 'FAIL'}")

    chief.handle("schedule review tomorrow at 3pm")
    r = chief.handle("schedule standup tomorrow at 3pm")
    print(f"Conflict detection:    {'PASS' if r['data'].get('conflict') else 'FAIL'}")

    r = chief.handle("summarize my emails")
    from database.models import Task
    n = db.query(Task).filter_by(source="email").count()
    print(f"Email -> tasks:        {'PASS' if n >= 3 else 'FAIL'} ({n} tasks extracted)")


if __name__ == "__main__":
    run()
