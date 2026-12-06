# API

All routes except `/api/auth/*` and `/api/health` need `Authorization: Bearer <token>`.
Interactive docs: http://localhost:8000/docs

| Method | Path | Purpose |
|---|---|---|
| POST | /api/auth/register, /api/auth/login | Get a token |
| POST | /api/chat `{message}` | Talk to the Chief of Staff |
| POST | /api/agents/{chief\|email\|task\|calendar\|reminder} `{message}` | Talk to one specific agent (same auth and approval rules) |
| GET | /api/briefing | Daily briefing |
| GET | /api/emails | Sync, analyze and prioritize inbox (creates tasks) |
| POST | /api/emails/{id}/draft | Draft a reply |
| POST | /api/emails/{id}/send `{body}` | Queue the reply for approval |
| GET/POST | /api/tasks | List / create |
| PATCH | /api/tasks/{id}/status?s=done | Update status |
| GET/POST | /api/calendar | List / schedule (conflict-checked) |
| GET/POST | /api/reminders, GET /api/reminders/due | Reminders |
| GET | /api/approvals | Approval queue |
| POST | /api/approvals/{id}/approve or /reject | Decide |
| GET | /api/approvals/audit/log | Audit trail |
