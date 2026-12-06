import { useCallback, useEffect, useState } from "react";
import { api, auth } from "../services/api";
import Briefing from "../components/Briefing";
import Approvals from "../components/Approvals";
import EmailInbox from "../components/EmailInbox";
import TaskList from "../components/TaskList";
import CalendarView from "../components/CalendarView";
import Chat from "../components/Chat";
import AgentTabs from "../components/AgentTabs";

export default function Dashboard({ user, onLogout }) {
  const [state, setState] = useState({ briefing: null, emails: [], tasks: [], events: [], approvals: [] });
  const [toasts, setToasts] = useState([]);
  const [view, setView] = useState("overview"); // overview | agents

  const refresh = useCallback(async () => {
    // Emails first: analysing the inbox creates tasks, which the other calls then read.
    const emails = await api.emails();
    const [tasks, events, approvals, briefing] = await Promise.all([api.tasks(), api.events(), api.approvals(), api.briefing()]);
    setState({ briefing, emails, tasks, events, approvals });
  }, []);

  useEffect(() => { refresh().catch(console.error); }, [refresh]);

  // poll for due reminders every 30s
  useEffect(() => {
    const id = setInterval(async () => {
      try {
        const due = await api.dueReminders();
        if (due.length) setToasts((t) => [...t, ...due]);
      } catch { /* ignore */ }
    }, 30000);
    return () => clearInterval(id);
  }, []);

  return (
    <div className="mx-auto max-w-7xl p-4 lg:p-6">
      <header className="flex items-center justify-between pb-2">
        <span className="font-serif text-xl">Chief of Staff</span>
        <nav className="flex gap-1" aria-label="Views">
          {[["overview", "Overview"], ["agents", "Talk to agents"]].map(([id, label]) => (
            <button key={id} onClick={() => setView(id)} aria-current={view === id}
                    className={`rounded-md px-3 py-1.5 text-sm ${view === id ? "bg-ink text-white" : "hover:bg-white"}`}>{label}</button>
          ))}
        </nav>
        <button onClick={() => { auth.clear(); onLogout(); }} className="text-sm underline">Sign out</button>
      </header>

      {toasts.length > 0 && (
        <div role="status" className="mb-3 space-y-1">
          {toasts.map((t) => (
            <div key={t.id} className="flex justify-between rounded-md bg-ink px-4 py-2 text-sm text-white">
              <span>Reminder: {t.text}</span>
              <button onClick={() => setToasts((x) => x.filter((y) => y.id !== t.id))} aria-label="Dismiss">Dismiss</button>
            </div>
          ))}
        </div>
      )}

      {view === "agents" ? (
        <div className="mx-auto max-w-3xl space-y-5">
          <Approvals items={state.approvals} onChange={refresh} />
          <AgentTabs onChange={refresh} />
        </div>
      ) : (
        <div className="grid gap-6 lg:grid-cols-[1fr_380px]">
          <div className="space-y-5 min-w-0">
            <Briefing briefing={state.briefing} name={user?.name?.split(" ")[0] || "there"} />
            <Approvals items={state.approvals} onChange={refresh} />
            <div className="grid gap-5 xl:grid-cols-2">
              <EmailInbox emails={state.emails} onChange={refresh} />
              <div className="space-y-5">
                <TaskList tasks={state.tasks} onChange={refresh} />
                <CalendarView events={state.events} onChange={refresh} />
              </div>
            </div>
          </div>
          <aside className="lg:sticky lg:top-6 h-[70vh] lg:h-[calc(100vh-3rem)]">
            <Chat onChange={refresh} />
          </aside>
        </div>
      )}
    </div>
  );
}
