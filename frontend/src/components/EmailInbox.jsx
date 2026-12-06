import { useState } from "react";
import { api } from "../services/api";

const badge = { high: "bg-ambersoft text-amber", medium: "bg-tealsoft text-teal", low: "bg-paper text-ink/60" };

export default function EmailInbox({ emails, onChange }) {
  const [open, setOpen] = useState(null);
  const [drafts, setDrafts] = useState({});

  async function draft(id) {
    const r = await api.draftReply(id);
    setDrafts((d) => ({ ...d, [id]: r.draft }));
  }
  async function send(id) { await api.sendReply(id, drafts[id]); onChange(); }

  return (
    <section aria-label="Inbox" className="rounded-lg border border-line bg-white">
      <h2 className="border-b border-line px-4 py-3 font-serif text-lg">Inbox</h2>
      <ul className="divide-y divide-line">
        {emails.map((e) => (
          <li key={e.id} className="px-4 py-3">
            <button className="w-full text-left" onClick={() => setOpen(open === e.id ? null : e.id)} aria-expanded={open === e.id}>
              <div className="flex items-start justify-between gap-2">
                <span className="text-sm font-medium">{e.subject}</span>
                <span className={`shrink-0 rounded px-1.5 py-0.5 text-xs ${badge[e.priority] || badge.low}`}>{e.priority}</span>
              </div>
              <p className="mt-0.5 text-sm text-ink/65">{e.summary}</p>
            </button>
            {open === e.id && (
              <div className="mt-2 space-y-2 text-sm">
                {e.action_items.length > 0 && (
                  <ul className="list-disc pl-5 text-ink/80">{e.action_items.map((a, i) => <li key={i}>{a}</li>)}</ul>
                )}
                {drafts[e.id] ? (
                  <>
                    <textarea className="w-full rounded-md border border-line p-2" rows={4} value={drafts[e.id]}
                              onChange={(ev) => setDrafts({ ...drafts, [e.id]: ev.target.value })} />
                    <button onClick={() => send(e.id)} className="rounded-md bg-teal px-3 py-1.5 text-white">Send for approval</button>
                  </>
                ) : (
                  <button onClick={() => draft(e.id)} className="rounded-md border border-line px-3 py-1.5">Draft a reply</button>
                )}
              </div>
            )}
          </li>
        ))}
        {!emails.length && <li className="px-4 py-6 text-sm text-ink/60">No mail yet. Ask “summarize my emails” to load your inbox.</li>}
      </ul>
    </section>
  );
}
