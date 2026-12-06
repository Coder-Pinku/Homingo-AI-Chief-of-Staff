<img width="1536" height="1024" alt="image" src="https://github.com/user-attachments/assets/1f79af4f-1319-485e-be5f-882d19882ffb" />


# Architecture

```
React dashboard  ->  FastAPI (/api/*)  ->  ChiefAgent
                                            ├─ EmailAgent     (summaries, priority, action items -> tasks, reply drafts)
                                            ├─ TaskAgent      (tasks, prioritisation, bills/refunds -> approvals)
                                            ├─ CalendarAgent  (scheduling, conflict detection, free-slot suggestion)
                                            └─ ReminderAgent  (reminders, daily briefing)
                                          tools/ -> services/ -> SQLite
                                          LLM: Gemini | OpenAI | mock (rule-based fallback)
```

## Request flow
1. `POST /api/chat` -> `ChiefAgent.handle`
2. `route()` asks the LLM for an intent; if there is no key or the call fails, regex rules are used.
3. A specialist agent extracts parameters (LLM JSON or heuristics) and calls `tools/`.
4. Risky actions never run directly. They go to the **approval queue** (`services/approval_service.py`).
5. Every action is written to `audit_log`.

## Trust and safety (the core of the problem statement)
| Concern | Mechanism |
|---|---|
| Money | `pay_bill` / `request_refund` always create an `Approval`; executed only after `POST /api/approvals/{id}/approve` |
| Outbound messages | `send_email` is approval-gated; replies are drafts first |
| Unknown actions | `permissions.requires_approval` fails closed |
| Private data | `permissions.redact` masks card, SSN and account numbers before any text reaches Gemini/OpenAI |
| Accountability | `audit_log` table, shown via `GET /api/approvals/audit/log` |
| Auth | PBKDF2 password hashing, JWT bearer tokens, every query scoped by `user_id` |

## Memory
- Short-term: last 10 turns per user (`memory/short_term.py`, in-process).
- Long-term: facts the user asks to remember (`memory` table), injected into general answers.
