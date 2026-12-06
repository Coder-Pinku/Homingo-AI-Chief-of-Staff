from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import User
from security.authentication import get_current_user
from agents.chief_agent import ChiefAgent

router = APIRouter(prefix="/api", tags=["chat"])


class ChatIn(BaseModel):
    message: str


@router.post("/chat")
def chat(body: ChatIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ChiefAgent(db, user.id).handle(body.message)


@router.get("/briefing")
def briefing(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from agents.reminder_agent import ReminderAgent
    return ReminderAgent(db, user.id).daily_briefing()
