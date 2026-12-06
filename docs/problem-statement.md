# Problem Statement

**Homingo Hack Days 2026 · Problem Statement A3: Personal Staff for Everyone**
**Project:** Homingo AI Chief of Staff · **Team:** Priyanka Dutta, Bipasha Saha

---

## 1. The problem

Wealthy people have personal assistants. They handle the inbox, book appointments, chase bills, set reminders and run errands. Everyone else does all of this alone, late and badly, spread across many apps.

An ordinary person's admin is fragmented:

- **Email** is a mix of urgent requests, bills and noise. Important action items get buried.
- **Tasks** live in a notes app, in a head, or nowhere. Nothing ranks them by urgency.
- **Calendars** are managed by hand, so double-bookings happen and nobody suggests a free slot.
- **Reminders** are set in yet another app and are not linked to the email or task that caused them.
- **Bills and refunds** get paid late, or never requested.

Existing tools each solve one slice. Nothing joins them into one assistant that understands the whole picture.

## 2. Why existing AI assistants fall short

Handing an AI agent the keys to someone's inbox and money is risky:

- An agent that acts without asking can **pay the wrong bill or send an email the user never approved**.
- Sending private data (card, SSN, account numbers) to a third-party AI model is a **privacy risk**.
- If an agent fails or an API key is missing, the whole product breaks.
- Users cannot see **what the agent did or why**.

The real problem is a **trusted** assistant, not just a capable one.

## 3. Problem we are solving

> **How can we give everyone a single AI assistant that manages their email, tasks, calendar, reminders and bills, and that never spends money, sends a message or exposes private data without the user's explicit control?**

## 4. Who it is for

Anyone without a human assistant: students, working professionals, parents, freelancers and small-business owners who juggle many small obligations and cannot pay for help.

## 5. Our approach

One chat box backed by a **Chief of Staff agent** that routes each request to a specialist:

| Agent | Responsibility |
|---|---|
| **Chief of Staff** | Understands the request and hands it to the right specialist. |
| **Email Agent** | Summarises each email, rates priority, extracts action items into tasks, drafts replies. |
| **Task Agent** | Creates and ranks tasks by priority and due date. Handles bills and refunds. |
| **Calendar Agent** | Books appointments, detects double-bookings, suggests the next free slot. |
| **Reminder Agent** | Sets reminders and writes a daily briefing. |

## 6. Design principles (trust by default)

1. **Human approval for risky actions.** Paying a bill, requesting a refund and sending an email always wait in an Approvals queue until the user clicks Approve.
2. **Fail closed.** Any action type the system does not recognise also requires approval.
3. **Privacy first.** Card, SSN and account numbers are masked before any text reaches an AI model.
4. **Transparency.** Every agent action is written to an audit log the user can read.
5. **Always works.** If the AI model is unavailable or no API key is set, the agents fall back to rule-based logic.
6. **Per-user data.** Passwords are hashed (PBKDF2), sessions use JWT, and every query is scoped to the signed-in user.

## 7. Success criteria

- A user can go from "Summarize my emails" to a ranked task list in one message.
- No payment, refund or outbound email happens without a recorded approval.
- A conflicting calendar booking is refused and a free slot is suggested.
- Sensitive numbers never appear in text sent to an external model.
- The app keeps working when the AI model call fails.

These are checked by the benchmark in `backend/evaluation/benchmark.py`: intent routing, payment gating, fail-closed policy, data redaction, double-booking detection and email-to-task extraction.

## 8. Scope and known limitations

In scope: the five agents, the approval queue, audit log, authentication and the React dashboard.

Out of scope for this submission (honest limitations):

- The inbox is demo data (five sample emails). Real Gmail needs Google OAuth.
- Payments and refunds are simulated. The approval flow is real, the money movement is a stub.
- Recent chat memory is in-process and resets on restart.
- Reminders show in the app only; there are no push or SMS notifications.

## 9. Data and storage

The app stores its data in a local **SQLite** database (`homingo.db`, managed with SQLAlchemy). Tables: `users`, `emails`, `tasks`, `events`, `reminders`, `approvals`, `memories` and `audit_log`. Every table is scoped by `user_id`. The tables are created automatically on first run, and the database file is git-ignored so no user data is ever committed.

## 10. Next steps

Real Gmail and Google Calendar sign-in, a real payment provider, and push notifications.

