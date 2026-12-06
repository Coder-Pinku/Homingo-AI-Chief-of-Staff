import re
from datetime import datetime, timedelta

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def parse_when(text: str, now: datetime | None = None) -> datetime | None:
    """Tiny natural-language date/time parser: 'tomorrow 3pm', 'friday at 10:30', 'today 18:00'."""
    now = now or datetime.now()
    t = text.lower()
    day = None
    if "tomorrow" in t:
        day = (now + timedelta(days=1)).date()
    elif "today" in t or "tonight" in t:
        day = now.date()
    else:
        for i, name in enumerate(WEEKDAYS):
            if name in t:
                delta = (i - now.weekday()) % 7 or 7
                day = (now + timedelta(days=delta)).date()
                break
    m = re.search(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)", t) or re.search(r"\bat\s+(\d{1,2})(?::(\d{2}))?\b()", t) \
        or re.search(r"\b(\d{1,2}):(\d{2})\b()", t)
    hour = minute = None
    if m:
        hour, minute = int(m.group(1)), int(m.group(2) or 0)
        if m.group(3) == "pm" and hour < 12: hour += 12
        if m.group(3) == "am" and hour == 12: hour = 0
    if day is None and hour is None:
        return None
    day = day or now.date()
    if hour is None:
        hour, minute = 9, 0
    result = datetime(day.year, day.month, day.day, hour, minute)
    if result < now and not any(k in t for k in ("today", "tonight")) and day == now.date():
        result += timedelta(days=1)
    return result


def parse_duration_minutes(text: str, default: int = 60) -> int:
    m = re.search(r"(\d+)\s*(hour|hr|h)\b", text.lower())
    if m: return int(m.group(1)) * 60
    m = re.search(r"(\d+)\s*(minute|min|m)\b", text.lower())
    return int(m.group(1)) if m else default


def iso(dt: datetime | None):
    return dt.isoformat() if dt else None


def from_iso(s: str | None) -> datetime | None:
    if not s: return None
    try:
        return datetime.fromisoformat(s.replace("Z", ""))
    except ValueError:
        return None
