import re
from datetime import datetime
from agents.base_agent import BaseAgent
from services import llm_service, calendar_service
from tools import reminder_tools, task_tools, gmail_tools
from tools.time_utils import parse_when
from database.models import Approval


class ReminderAgent(BaseAgent):
    name = "reminder_agent"

    def handle(self, message: str) -> dict:
        if re.search(r"\bbrief", message.lower()):
            return self.daily_briefing()
        when = parse_when(message)
        if not when:
            return self.result("When should I remind you? For example: “remind me to call mum tomorrow at 6pm”.")
        text = re.sub(r"(?i)^(please\s+)?remind me\s*(to)?\s*", "", message)
        text = re.sub(r"(?i)\s*(on|at|by|tomorrow|today|tonight)\b.*$", "", text).strip() or message
        r = reminder_tools.create_reminder(self.db, self.user_id, text, when)
        self.log("create_reminder", text)
        return self.result(f"I'll remind you to {text} on {when.strftime('%a %b %d at %H:%M')}.", reminder_id=r.id)

    def daily_briefing(self) -> dict:
        events = calendar_service.events_today(self.db, self.user_id)
        tasks = task_tools.list_tasks(self.db, self.user_id)[:5]
        emails = [e for e in gmail_tools.list_emails(self.db, self.user_id) if e.priority == "high"][:3]
        pending = self.db.query(Approval).filter_by(user_id=self.user_id, status="pending").count()
        reminders = reminder_tools.list_reminders(self.db, self.user_id)[:3]

        facts = {
            "date": datetime.now().strftime("%A, %B %d"),
            "events": [f"{e.start.strftime('%H:%M')} {e.title}" for e in events],
            "top_tasks": [f"{t.title} ({t.priority})" for t in tasks],
            "urgent_emails": [e.subject for e in emails],
            "reminders": [f"{r.remind_at.strftime('%a %H:%M')} {r.text}" for r in reminders],
            "pending_approvals": pending,
        }
        narrative = llm_service.ask_text(
            "You are a warm, concise chief of staff. Write a morning briefing in under 120 words, plain text.",
            str(facts))
        if not narrative:
            narrative = (f"Good morning. Today is {facts['date']}. "
                         f"You have {len(events)} event(s) and {len(tasks)} open task(s) in focus. "
                         + (f"Most urgent: {tasks[0].title}. " if tasks else "")
                         + (f"{len(emails)} high-priority email(s) need a look. " if emails else "")
                         + (f"{pending} action(s) are waiting for your approval." if pending else ""))
        return {"reply": narrative, "data": facts}

    def handle_briefing(self, message: str) -> dict:
        return self.daily_briefing()
