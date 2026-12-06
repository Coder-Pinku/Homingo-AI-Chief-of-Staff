import json, re
from agents.base_agent import BaseAgent
from services import llm_service, email_service
from tools import gmail_tools, task_tools
from tools.time_utils import parse_when, from_iso
from database.models import Email, Task

SYSTEM = ("You are the Email Agent of a personal chief of staff. Summarize the email in one sentence, "
          "rate priority (high|medium|low), and extract concrete action items for the recipient. "
          'Return JSON: {"summary": str, "priority": "high|medium|low", '
          '"action_items": [{"title": str, "due": ISO-8601 or null, "kind": "task|bill|refund", "amount": number|null}]}')

URGENT = ("urgent", "asap", "due", "deadline", "tomorrow", "today", "overdue", "late fee")
PROMO = ("unsubscribe", "% off", "sale", "deal", "newsletter")
ACTION = ("please", "need", "must", "submit", "confirm", "pay", "send", "book", "reply")


def _heuristic(e: Email) -> dict:
    text = f"{e.subject}. {e.body}"
    low = text.lower()
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", e.body) if s.strip()]
    summary = (sentences[1] if len(sentences) > 1 and len(sentences[0]) < 12 else sentences[0])[:160] if sentences else e.subject
    if any(k in low for k in PROMO):
        return {"summary": summary, "priority": "low", "action_items": []}
    priority = "high" if any(k in low for k in URGENT) else "medium"
    amount = re.search(r"\$(\d+(?:\.\d+)?)", e.body)
    items = []
    for s in sentences:
        if any(k in s.lower() for k in ACTION):
            kind = "bill" if ("bill" in low and "pay" in s.lower()) else "refund" if "refund" in low else "task"
            items.append({"title": s.rstrip("."), "due": None, "kind": kind,
                          "amount": float(amount.group(1)) if kind in ("bill", "refund") and amount else None})
    return {"summary": summary, "priority": priority, "action_items": items}


class EmailAgent(BaseAgent):
    name = "email_agent"

    def analyze(self, e: Email, create_tasks=True) -> Email:
        out = llm_service.ask_json(SYSTEM, f"From: {e.sender}\nSubject: {e.subject}\n\n{e.body}") or _heuristic(e)
        items = out.get("action_items", [])
        gmail_tools.save_analysis(self.db, e, out.get("summary", ""), out.get("priority", "medium"),
                                  [i["title"] for i in items])
        if create_tasks:
            existing = {t.title for t in self.db.query(Task).filter_by(user_id=self.user_id)}
            for i in items:
                if i["title"] in existing:
                    continue
                due = from_iso(i.get("due")) or parse_when(f"{i['title']} {e.subject}")
                task_tools.create_task(self.db, self.user_id, i["title"], due=due,
                                       priority="high" if out["priority"] == "high" else "medium",
                                       kind=i.get("kind", "task"), amount=i.get("amount"), source="email")
        self.log("analyze_email", e.subject)
        return e

    def analyze_all(self) -> list[Email]:
        email_service.sync(self.db, self.user_id)
        emails = gmail_tools.list_emails(self.db, self.user_id)
        for e in emails:
            if e.priority == "unknown":
                self.analyze(e)
        order = {"high": 0, "medium": 1, "low": 2, "unknown": 3}
        return sorted(emails, key=lambda e: order.get(e.priority, 3))

    def draft_reply(self, email_id: int) -> str | None:
        e = self.db.query(Email).filter_by(id=email_id, user_id=self.user_id).first()
        if not e:
            return None
        draft = llm_service.ask_text(
            "Write a short, polite email reply on behalf of the user. No placeholders.",
            f"Subject: {e.subject}\n\n{e.body}") or \
            f"Hi,\n\nThanks for your message about \"{e.subject}\". I've noted it and will follow up shortly.\n\nBest regards"
        e.draft_reply = draft
        self.db.commit()
        self.log("draft_reply", e.subject)
        return draft

    def handle(self, message: str) -> dict:
        emails = self.analyze_all()
        top = [e for e in emails if e.priority in ("high", "medium")][:4]
        lines = [f"• [{e.priority.upper()}] {e.subject}: {e.summary}" for e in top]
        n_tasks = self.db.query(Task).filter_by(user_id=self.user_id, source="email").count()
        reply = (f"You have {len(emails)} emails; {sum(e.priority == 'high' for e in emails)} need attention.\n"
                 + "\n".join(lines) + f"\n\nI turned them into {n_tasks} tasks on your list.")
        return self.result(reply, emails=[e.id for e in top])
