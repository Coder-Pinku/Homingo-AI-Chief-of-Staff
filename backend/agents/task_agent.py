import re
from agents.base_agent import BaseAgent
from services import llm_service, approval_service
from tools import task_tools
from tools.time_utils import parse_when, from_iso

SYSTEM = ('Extract a task command. Return JSON: {"action": "create|list|complete|pay_bill|refund", '
          '"title": str|null, "due": ISO-8601|null, "priority": "high|medium|low", '
          '"amount": number|null, "payee": str|null}. Today is {today}.')


def _heuristic(msg: str) -> dict:
    low = msg.lower()
    amount = re.search(r"\$?\s?(\d+(?:\.\d+)?)", msg)
    if re.search(r"\b(pay|paying)\b", low):
        payee = re.search(r"(?:pay|paying)(?:\s+the|\s+my)?(?:\s+\$?\d+(?:\.\d+)?)?\s+(.*?)(?:\s+bill|\s+by|\s+on|\s+for|$)", low)
        return {"action": "pay_bill", "amount": float(amount.group(1)) if amount else None,
                "payee": (payee.group(1).strip() if payee and payee.group(1) else "payee"), "title": msg}
    if "refund" in low:
        who = re.search(r"\bfrom\s+([\w&.\- ]+?)(?:\s+(?:for|on|by)\b|$)", msg, re.I)
        return {"action": "refund", "amount": float(amount.group(1)) if amount else None,
                "payee": who.group(1).strip() if who else "merchant", "title": msg}
    if re.search(r"\b(done|finished|completed?|mark)\b", low):
        return {"action": "complete", "title": msg}
    if re.search(r"\b(list|show|what|prioriti[sz]e|todo|to-do|my tasks)\b", low) and "add" not in low:
        return {"action": "list"}
    title = re.sub(r"(?i)^(please\s+)?(add|create|new)\s+(a\s+)?(task|todo)?\s*(to|:)?\s*", "", msg).strip()
    pr = "high" if re.search(r"urgent|asap|important", low) else "medium"
    return {"action": "create", "title": title or msg, "priority": pr}


class TaskAgent(BaseAgent):
    name = "task_agent"

    def handle(self, message: str) -> dict:
        from datetime import datetime
        p = llm_service.ask_json(SYSTEM.replace("{today}", datetime.now().strftime("%Y-%m-%d %A")), message) or _heuristic(message)
        action = p.get("action", "create")

        if action in ("pay_bill", "refund"):
            return self._money(p, message)
        if action == "complete":
            t = task_tools.find_by_text(self.db, self.user_id, message)
            if not t:
                return self.result("I couldn't find a matching open task. Which one did you finish?")
            task_tools.set_status(self.db, self.user_id, t.id, "done")
            self.log("complete_task", t.title)
            return self.result(f"Marked “{t.title}” as done.", task_id=t.id)
        if action == "list":
            tasks = task_tools.list_tasks(self.db, self.user_id)[:6]
            if not tasks:
                return self.result("Your list is clear. Nothing open right now.")
            lines = [f"{i+1}. {t.title} ({t.priority}{', due ' + t.due.strftime('%a %H:%M') if t.due else ''})"
                     for i, t in enumerate(tasks)]
            return self.result("Here's what to focus on, most urgent first:\n" + "\n".join(lines), tasks=[t.id for t in tasks])

        due = from_iso(p.get("due")) or parse_when(message)
        t = task_tools.create_task(self.db, self.user_id, p.get("title") or message, due=due,
                                   priority=p.get("priority", "medium"))
        self.log("create_task", t.title)
        return self.result(f"Added task “{t.title}”" + (f", due {due.strftime('%a %b %d %H:%M')}." if due else "."), task_id=t.id)

    def _money(self, p: dict, message: str) -> dict:
        amount = p.get("amount")
        if not amount:
            return self.result("How much should I pay? I need an amount before I can prepare the payment.")
        action = "pay_bill" if p["action"] == "pay_bill" else "request_refund"
        who = p.get("payee") or "payee"
        task = task_tools.find_by_text(self.db, self.user_id, message)
        key = "payee" if action == "pay_bill" else "merchant"
        a = approval_service.create(
            self.db, self.user_id, action,
            f"{'Pay' if action == 'pay_bill' else 'Request refund of'} ${amount:.2f} {'to' if action == 'pay_bill' else 'from'} {who}",
            {key: who, "amount": amount, "task_id": task.id if task else None})
        self.log(f"queued:{action}", f"${amount} {who}")
        return self.result(f"I've prepared that ({action.replace('_', ' ')}, ${amount:.2f}, {who}). "
                           "Nothing is sent until you approve it in the Approvals panel.", approval_id=a.id)
