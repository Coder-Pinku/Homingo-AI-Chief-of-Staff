# Homingo AI Chief of Staff

> A personal chief of staff for everyone: one assistant for your email, tasks, calendar, reminders and bills, that asks before it spends money or sends anything.

Built for **Homingo Hack Days 2026, Problem Statement A3: Personal Staff for Everyone.**

**Demo video:** `<[https://drive.google.com/drive/folders/1BC2fdKOEdKOdBCJY2XlY3wsgwklBHFcJ?usp=drive_link](https://drive.google.com/drive/folders/1BC2fdKOEdKOdBCJY2XlY3wsgwklBHFcJ?usp=sharing)>`  


---

## The problem

Wealthy people have assistants who handle mail, appointments, bills and errands. Everyone else does it alone, late and badly, across many apps. We built one assistant that reads your inbox, turns it into tasks, books your time, reminds you, and prepares payments, while keeping a person in control of anything risky.

## What it does

| Agent | What you get |
|---|---|
| **Chief of Staff** | One chat box. Understands what you ask and sends it to the right specialist. |
| **Email Agent** | Summarizes each email, rates priority (high / medium / low), extracts action items and turns them into tasks. Drafts replies. |
| **Task Agent** | Creates and ranks tasks by priority and due date. Handles bills and refunds. |
| **Calendar Agent** | Books appointments, detects double-bookings, suggests the next free slot. |
| **Reminder Agent** | Sets reminders and writes a daily briefing. |

The dashboard has two views: **Overview** (briefing, approvals, inbox, tasks, calendar, chat) and **Talk to agents** (one tab per agent, so you can speak to a specialist directly).

### Built to be trusted with money and private data

- **Human approval for risky actions.** Paying a bill, requesting a refund and sending an email never happen automatically. They wait in the Approvals panel until you click Approve.
- **Fail-closed.** Any action type the system does not recognise also needs approval.
- **Private data stays private.** Card, SSN and account numbers are masked before any text is sent to an AI model.
- **Audit log.** Every agent action is recorded (`GET /api/approvals/audit/log`).
- **Per-user data.** Passwords are hashed (PBKDF2), sessions use JWT, and every query is scoped to the signed-in user.

## Quick start

**You need:** Python 3.11 or newer and Node.js 18 or newer. No API key is required: the default `mock` mode uses built-in rules.

### 1. Backend (terminal 1)

```bash
cd backend
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
# Windows: copy .env.example .env      macOS/Linux: cp .env.example .env
python -m uvicorn main:app --reload --port 8000
```

You should see `Uvicorn running on http://127.0.0.1:8000`. API docs: http://localhost:8000/docs

### 2. Frontend (terminal 2)

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**, create an account, and you are in.

### 3. Try it (about 90 seconds)

In the chat box, type these one at a time:

1. `Summarize my emails` : the inbox fills and tasks appear.
2. `What should I do first?` : tasks ranked by urgency.
3. `Pay 84.50 electricity bill` : an amber **Waiting for your approval** box appears. Nothing is paid until you click **Approve**.
4. `Schedule dentist tomorrow at 3pm`, then `Schedule standup tomorrow at 3pm` : the second is refused as a clash, with a free slot suggested.
5. `Remind me to call mum tomorrow at 6pm`
6. Open an email and click **Draft a reply**, then **Send for approval**.

You can also open **Talk to agents** (top of the page) and use the suggestion chips on each agent's tab.

To reset all data, stop the backend and delete `backend/homingo.db`.

### Optional: use a real AI model

Edit `backend/.env`:

```
LLM_PROVIDER=gemini          # or openai
GEMINI_API_KEY=your-key      # or OPENAI_API_KEY
```

If a model call fails for any reason, the agents fall back to the rule-based mode automatically, so the app keeps working.

## AI tools, models and libraries

**AI models (optional, switchable in `.env`)**
- Google Gemini via the Gemini REST API (default model name `gemini-2.0-flash`, configurable with `GEMINI_MODEL`)
- OpenAI Chat Completions API (default `gpt-4o-mini`, configurable with `OPENAI_MODEL`)
- `mock`: deterministic rule-based fallback, no API key needed (used for tests and the default demo)

**Backend:** Python, FastAPI, Uvicorn, SQLAlchemy (SQLite), Pydantic, PyJWT, httpx, python-dotenv, email-validator

**Frontend:** React 18, Vite, Tailwind CSS 4

**AI-assisted development:** the code was written with help from Anthropic's Claude as a coding assistant and reviewed and tested by the team.

## Architecture

```text
React dashboard -> FastAPI -> Chief of Staff agent
                                ├─ Email Agent
                                ├─ Task Agent
                                ├─ Calendar Agent
                                └─ Reminder Agent
                              tools -> services -> SQLite
                              LLM: Gemini | OpenAI | rule-based fallback
                              Risky actions -> Approval queue -> user decides
```

More detail: [docs/architecture.md](docs/architecture.md), [docs/api_documentation.md](docs/api_documentation.md), [docs/research_methodology.md](docs/research_methodology.md).


<h2>Screenshots</h2>

<h3>Dashboard</h3>
<p align="center">
  <img src="assets/screenshorts/AI_Chief_Staff_Dashboard.png" width="800">
</p>

<h3>Chat With AI Agent</h3>
<p align="center">
  <img src="assets/screenshorts/Demo1.png" width="800">
</p>

<h3>Calendar Management</h3>
<p align="center">
  <img src="assets/screenshorts/Calendar_Agent.png" width="800">
</p>

<h3>Email Management</h3>
<p align="center">
  <img src="assets/screenshorts/Email_Agent.png" width="800">
</p>

<h3>Reminder Management</h3>
<p align="center">
  <img src="assets/screenshorts/Reminder_Agent.png" width="800">
</p>

<h3>Task Management</h3>
<p align="center">
  <img src="assets/screenshorts/Task_Agent.png" width="800">
</p>


## Project structure

```text
Homingo-AI-Chief-of-Staff
├── backend/
│   ├── agents/        chief, email, task, calendar, reminder agents
│   ├── tools/         inbox, calendar, task, reminder tools
│   ├── memory/        short-term (recent turns) and long-term (saved facts)
│   ├── api/           REST routes: auth, chat, tasks, calendar, emails, reminders, approvals
│   ├── services/      LLM, email, calendar, notifications, approvals, payments
│   ├── security/      authentication and approval policy, data redaction
│   ├── database/      SQLAlchemy models
│   ├── evaluation/    benchmark.py
│   └── main.py
├── frontend/          React dashboard (components, pages, services)
├── frontend-demo/     Standalone demo UI by Bipasha (sample data, no backend needed)
├── docs/
├── README.md  CONTRIBUTING.md  LICENSE
```

## Evaluation

```bash
cd backend
python -m evaluation.benchmark
```

Checks intent routing (10 labelled requests), payment gating, fail-closed policy, data redaction, double-booking detection and email-to-task extraction.

## Honest limitations

- **The inbox is demo data** (five sample emails). Connecting real Gmail means implementing `fetch_from_gmail()` in `backend/tools/gmail_tools.py` with Google OAuth.
- **Payments and refunds are simulated.** The approval flow is real; the money movement is a stub in `backend/services/payment_service.py`.
- **Memory of recent chat turns is in-process** and resets when the server restarts. Saved facts persist in the database.
- Reminders appear in the app while it is open; there are no push or SMS notifications yet.

## Roadmap

- [x] Phase 1: project setup, frontend dashboard, FastAPI backend
- [x] Phase 2: Email, Task, Calendar and Reminder agents
- [x] Phase 3: agent orchestration, dashboard integration, user authentication
- [x] Phase 4: deployment, final demo, hackathon submission
- [x] Next: real Gmail and Google Calendar sign-in, real payment provider, push notifications

## Team

Priyanka Dutta and Bipasha Saha

## License

MIT. See [LICENSE](LICENSE).
