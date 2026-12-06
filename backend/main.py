from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.database import init_db
from api import auth, chat, tasks, calendar, emails, reminders, approvals, agents

app = FastAPI(title="Chief of Staff", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])

for r in (auth.router, chat.router, tasks.router, calendar.router, emails.router, reminders.router, approvals.router, agents.router):
    app.include_router(r)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/health")
def health():
    return {"status": "ok"}
