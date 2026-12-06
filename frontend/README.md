> **Standalone demo UI by Bipasha Saha.** Runs on its own in Demo mode with sample data and no backend or login,
> which makes it a good backup for screen recordings. Its agent tabs are also built into the main app
> (`frontend/`, "Talk to agents" view), where they use the real backend. The backend section below is the
> original note; the main backend does not expose these unauthenticated routes on purpose.

# Chief of Staff – React dashboard

Tabs: **Chief · Email · Calendar · Reminder · Task**. Each tab chats with one agent.

## Run
```bash
npm install
cp .env.example .env     # set VITE_API_URL if your backend isn't on :8000
npm run dev              # http://localhost:5173
```
Demo mode (sidebar toggle, on by default) works with no backend.

## Connect your Python backend
Your notebook has the agent classes but no web routes. Expose them, e.g. with FastAPI:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])

class Msg(BaseModel):
    user_id: int
    message: str

@app.post("/api/chief")
def chief(m: Msg, db=Depends(get_db)):    return ChiefAgent(db, m.user_id).handle(m.message)
@app.post("/api/email")
def email(m: Msg, db=Depends(get_db)):    return EmailAgent(db, m.user_id).handle(m.message)
@app.post("/api/calendar")
def cal(m: Msg, db=Depends(get_db)):      return CalendarAgent(db, m.user_id).handle(m.message)
@app.post("/api/reminder")
def rem(m: Msg, db=Depends(get_db)):      return ReminderAgent(db, m.user_id).handle(m.message)
@app.post("/api/task")
def task(m: Msg, db=Depends(get_db)):     return TaskAgent(db, m.user_id).handle(m.message)
```
Different paths? Edit `ENDPOINTS` in `src/api.js`. Responses must look like `{reply, data, intent, agent}`.
