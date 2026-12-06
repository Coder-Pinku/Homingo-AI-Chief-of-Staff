from sqlalchemy.orm import Session
from security.permissions import audit


class BaseAgent:
    name = "base"

    def __init__(self, db: Session, user_id: int):
        self.db = db
        self.user_id = user_id

    def log(self, action: str, detail: str = ""):
        audit(self.db, self.user_id, self.name, action, detail)

    @staticmethod
    def result(reply: str, **data) -> dict:
        return {"reply": reply, "data": data}
