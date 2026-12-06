import re
from datetime import datetime, timedelta
from agents.base_agent import BaseAgent
from services import llm_service
from tools import calendar_tools
from tools.time_utils import parse_when, parse_duration_minutes, from_iso

SYSTEM = ('Extract a calendar command. Return JSON: {"action": "schedule|view", "title": str|null, '
          '"start": ISO-8601|null, "duration_minutes": int, "location": str|null}. Today is {today}.')


def _heuristic(msg: str) -> dict:
    low = msg.lower()
    if re.search(r"\b(schedule|book|set up|add|meeting with|appointment|call with)\b", low) and parse_when(msg):
        title = re.sub(r"(?i)\b(please\s+)?(schedule|book|set up|add)\s+(a|an|my)?\s*", "", msg)
        title = re.sub(r"(?i)\s*(tomorrow|today|tonight|monday|tuesday|wednesday|thursday|friday|saturday|sunday)?\s*(at\s+)?\d{1,2}(:\d{2})?\s*(am|pm)?.*$", "", title).strip(" ,.")
        return {"action": "schedule", "title": title or "Appointment", "duration_minutes": parse_duration_minutes(msg)}
    return {"action": "view"}


class CalendarAgent(BaseAgent):
    name = "calendar_agent"

    def handle(self, message: str) -> dict:
        p = llm_service.ask_json(SYSTEM.replace("{today}", datetime.now().strftime("%Y-%m-%d %A")), message) or _heuristic(message)
        if p.get("action") == "schedule":
            start = from_iso(p.get("start")) or parse_when(message)
            if not start:
                return self.result("What day and time should I book it for?")
            return self.schedule(p.get("title") or "Appointment", start, int(p.get("duration_minutes") or 60), p.get("location"))
        return self.view()

    def schedule(self, title: str, start: datetime, minutes: int = 60, location=None) -> dict:
        end = start + timedelta(minutes=minutes)
        conflicts = calendar_tools.find_conflicts(self.db, self.user_id, start, end)
        if conflicts:
            alt = calendar_tools.suggest_slot(self.db, self.user_id, start, minutes)
            c = conflicts[0]
            msg = f"That clashes with “{c.title}” ({c.start.strftime('%H:%M')}–{c.end.strftime('%H:%M')})."
            if alt:
                msg += f" The next free slot is {alt.strftime('%a %H:%M')}. Say “book {title} at {alt.strftime('%H:%M')}” to confirm."
            return self.result(msg, conflict=True)
        e = calendar_tools.create_event(self.db, self.user_id, title, start, end, location)
        self.log("create_event", title)
        return self.result(f"Booked “{e.title}” on {start.strftime('%a %b %d, %H:%M')}–{end.strftime('%H:%M')}.", event_id=e.id)

    def view(self, days: int = 7) -> dict:
        now = datetime.now()
        events = calendar_tools.list_events(self.db, self.user_id, now, now + timedelta(days=days))
        if not events:
            return self.result("Your calendar is open for the next 7 days.")
        lines = [f"• {e.start.strftime('%a %H:%M')} {e.title}" for e in events[:8]]
        return self.result("Coming up:\n" + "\n".join(lines), events=[e.id for e in events])
