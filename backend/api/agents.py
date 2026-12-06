from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import User
from security.authentication import get_current_user
from agents.chief_agent import ChiefAgent
from agents.email_agent import EmailAgent
from agents.task_agent import TaskAgent
from agents.calendar_agent import CalendarAgent
from agents.reminder_agent import ReminderAgent

router = APIRouter(prefix="/api/agents", tags=["agents"])

AGENTS = {"chief": ChiefAgent, "email": EmailAgent, "task": TaskAgent,
          "calendar": CalendarAgent, "reminder": ReminderAgent}


class AgentIn(BaseModel):
    message: str


@router.post("/{name}")
def talk_to_agent(name: str, body: AgentIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Talk to one specialist directly. Same auth and approval rules as /api/chat."""
    if name not in AGENTS:
        raise HTTPException(404, f"Unknown agent '{name}'. Choose from: {', '.join(AGENTS)}")
    res = AGENTS[name](db, user.id).handle(body.message)
    res.setdefault("agent", "chief_of_staff" if name == "chief" else f"{name}_agent")
    return res
