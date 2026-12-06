import { api } from "../services/api";

const dot = { high: "bg-amber", medium: "bg-teal", low: "bg-line" };

export default function TaskList({ tasks, onChange }) {
  async function done(id) { await api.setTaskStatus(id, "done"); onChange(); }
  return (
    <section aria-label="Tasks" className="rounded-lg border border-line bg-white">
      <h2 className="border-b border-line px-4 py-3 font-serif text-lg">Tasks, most urgent first</h2>
      <ul className="divide-y divide-line">
        {tasks.map((t) => (
          <li key={t.id} className="flex items-start gap-3 px-4 py-3">
            <input type="checkbox" aria-label={`Mark ${t.title} done`} onChange={() => done(t.id)} className="mt-1" />
            <div className="min-w-0 flex-1">
              <p className="text-sm">{t.title}</p>
              <p className="mt-0.5 flex items-center gap-2 text-xs text-ink/55">
                <span className={`inline-block h-2 w-2 rounded-full ${dot[t.priority]}`} aria-hidden />
                {t.priority}
                {t.due && <span>due {new Date(t.due).toLocaleString([], { weekday: "short", hour: "2-digit", minute: "2-digit" })}</span>}
                {t.amount && <span>${t.amount.toFixed(2)}</span>}
                {t.source === "email" && <span>from email</span>}
              </p>
            </div>
          </li>
        ))}
        {!tasks.length && <li className="px-4 py-6 text-sm text-ink/60">Nothing open. Add one in the chat.</li>}
      </ul>
    </section>
  );
}
