import re
from agents.base_agent import BaseAgent
from agents.email_agent import EmailAgent
from agents.task_agent import TaskAgent
from agents.calendar_agent import CalendarAgent
from agents.reminder_agent import ReminderAgent
from services import llm_service
from memory import short_term, long_term

ROUTER_SYSTEM = ('Classify the user message for a personal chief-of-staff assistant. Return JSON {"intent": X} where X is one of: '
                 "email, task, calendar, reminder, briefing, remember, general.")

RULES = [  # (intent, regex) checked in order
    ("remember", r"\b(remember that|remember i|note that|my .* is)\b"),
    ("briefing", r"\b(brief(ing)?|summary of my day|plan my day|morning|what.?s (on )?today)\b"),
    ("reminder", r"\bremind\b"),
    ("email", r"\b(email|emails|inbox|mail|unread)\b"),
    ("calendar", r"\b(schedule|calendar|meeting|appointment|book .*(at|on)|free slot|agenda)\b"),
    ("task", r"\b(what should i|task|todo|to-do|pay|bill|refund|done|finished|priorit|add)\b"),
]


class ChiefAgent(BaseAgent):
    """Single entry point: understands intent, delegates to a specialist, returns one unified answer."""
    name = "chief_of_staff"

    def route(self, message: str) -> str:
        out = llm_service.ask_json(ROUTER_SYSTEM, message)
        if out and out.get("intent") in ("email", "task", "calendar", "reminder", "briefing", "remember", "general"):
            return out["intent"]
        low = message.lower()
        for intent, pat in RULES:
            if re.search(pat, low):
                return intent
        return "general"

    def handle(self, message: str) -> dict:
        short_term.add(self.user_id, "user", message)
        intent = self.route(message)
        self.log("route", f"{intent}: {message[:80]}")

        if intent == "email":
            res = EmailAgent(self.db, self.user_id).handle(message)
        elif intent == "task":
            res = TaskAgent(self.db, self.user_id).handle(message)
        elif intent == "calendar":
            res = CalendarAgent(self.db, self.user_id).handle(message)
        elif intent == "reminder":
            res = ReminderAgent(self.db, self.user_id).handle(message)
        elif intent == "briefing":
            res = ReminderAgent(self.db, self.user_id).daily_briefing()
        elif intent == "remember":
            fact = re.sub(r"(?i)^(please\s+)?(remember|note)( that)?\s*", "", message)
            long_term.remember(self.db, self.user_id, fact)
            res = self.result(f"Got it. I'll remember: {fact}")
        else:
            res = self._general(message)

        res["intent"] = intent
        res["agent"] = {"email": "email_agent", "task": "task_agent", "calendar": "calendar_agent",
                        "reminder": "reminder_agent", "briefing": "reminder_agent"}.get(intent, self.name)
        short_term.add(self.user_id, "assistant", res["reply"])
        return res

    def _general(self, message: str) -> dict:
        facts = long_term.recall(self.db, self.user_id)
        history = short_term.get(self.user_id)
        reply = llm_service.ask_text(
            "You are a trusted personal chief of staff. Be brief and practical. Never claim to have taken actions you didn't. "
            f"Known facts about the user: {facts}",
            "\n".join(f"{h['role']}: {h['content']}" for h in history))
        if not reply:
            reply = ("I can summarize your inbox, manage tasks and bills, schedule appointments, set reminders, "
                     "and give you a daily briefing. Try: “summarize my emails” or “schedule dentist tomorrow at 3pm”.")
        return self.result(reply)
