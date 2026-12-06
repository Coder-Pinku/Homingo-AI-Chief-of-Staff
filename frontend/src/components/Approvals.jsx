import { api } from "../services/api";

export default function Approvals({ items, onChange }) {
  const pending = items.filter((a) => a.status === "pending");
  if (!pending.length) return null;

  async function decide(id, d) { await api.decide(id, d); onChange(); }

  return (
    <section aria-label="Waiting for your approval" className="rounded-lg border border-amber/40 bg-ambersoft p-4">
      <h2 className="font-serif text-lg">Waiting for your approval</h2>
      <p className="text-sm text-ink/70 mb-3">I won't spend money or send anything until you confirm.</p>
      <ul className="space-y-2">
        {pending.map((a) => (
          <li key={a.id} className="flex flex-wrap items-center justify-between gap-2 rounded-md bg-white px-3 py-2">
            <span className="text-sm">{a.description}</span>
            <span className="flex gap-2">
              <button onClick={() => decide(a.id, "reject")} className="rounded-md border border-line px-3 py-1 text-sm">Reject</button>
              <button onClick={() => decide(a.id, "approve")} className="rounded-md bg-amber px-3 py-1 text-sm text-white">Approve</button>
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
