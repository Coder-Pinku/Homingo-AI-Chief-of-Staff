import { useEffect, useRef, useState } from "react";
import { api } from "../services/api";
import { AGENTS } from "../services/agents";

export default function AgentTabs({ onChange }) {
  const [active, setActive] = useState("chief");
  const [chats, setChats] = useState(() => Object.fromEntries(AGENTS.map((a) => [a.id, []])));
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const box = useRef(null);
  const agent = AGENTS.find((a) => a.id === active);
  const msgs = chats[active];

  useEffect(() => { if (box.current) box.current.scrollTop = box.current.scrollHeight; }, [msgs, busy, active]);
  const push = (id, m) => setChats((c) => ({ ...c, [id]: [...c[id], m] }));

  async function send(t) {
    t = t.trim();
    if (!t || busy) return;
    const id = active;
    setText("");
    push(id, { role: "user", content: t });
    setBusy(true);
    try {
      const r = await api.agentChat(id, t);
      push(id, { role: "assistant", content: r.reply, agent: r.agent, intent: r.intent, data: r.data });
      onChange?.();
    } catch (e) {
      push(id, { role: "assistant", error: true, content: `Something went wrong: ${e.message}` });
    } finally { setBusy(false); }
  }

  return (
    <section aria-label="Talk to a specific agent" className="rounded-lg border border-line bg-white">
      <div role="tablist" className="flex flex-wrap gap-1 border-b border-line p-2">
        {AGENTS.map((a) => (
          <button key={a.id} role="tab" aria-selected={a.id === active} onClick={() => setActive(a.id)}
                  className={`rounded-md px-3 py-1.5 text-sm ${a.id === active ? "bg-teal text-white" : "hover:bg-paper"}`}>
            <span aria-hidden className="mr-1.5">{a.icon}</span>{a.label}
            {chats[a.id].length > 0 && <span className="ml-1.5 text-xs opacity-70">{chats[a.id].length}</span>}
          </button>
        ))}
      </div>

      <div className="px-4 pt-4">
        <h2 className="font-serif text-xl">{agent.title}</h2>
        <p className="text-sm text-ink/65">{agent.blurb}</p>
        <div className="mt-3 flex flex-wrap gap-1.5">
          {agent.chips.map((c) => (
            <button key={c} disabled={busy} onClick={() => send(c)}
                    className="rounded-full border border-line px-2.5 py-1 text-xs hover:bg-tealsoft disabled:opacity-50">{c}</button>
          ))}
        </div>
      </div>

      <div ref={box} className="h-[46vh] space-y-3 overflow-y-auto px-4 py-4" aria-live="polite">
        {!msgs.length && <p className="text-sm text-ink/55">Nothing here yet. Try a suggestion above or type below.</p>}
        {msgs.map((m, i) => (
          <div key={i} className={m.role === "user" ? "flex justify-end" : ""}>
            <div className="max-w-[85%]">
              <div className={`whitespace-pre-wrap rounded-lg px-3 py-2 text-sm leading-relaxed ${
                m.role === "user" ? "bg-teal text-white" : m.error ? "bg-ambersoft text-amber" : "bg-paper"}`}>{m.content}</div>
              {m.role === "assistant" && !m.error && (
                <div className="mt-1 flex flex-wrap gap-1.5 text-xs text-ink/55">
                  {m.agent && <span>{m.agent.replace("_", " ")}</span>}
                  {m.intent && <span>intent: {m.intent}</span>}
                  {m.data?.conflict && <span className="text-amber">conflict</span>}
                  {m.data?.approval_id && <span className="text-amber">awaiting your approval</span>}
                </div>
              )}
            </div>
          </div>
        ))}
        {busy && <p className="text-sm text-ink/50">Working on it…</p>}
      </div>

      <form onSubmit={(e) => { e.preventDefault(); send(text); }} className="flex gap-2 border-t border-line p-3">
        <input value={text} onChange={(e) => setText(e.target.value)} placeholder={agent.placeholder} aria-label="Message"
               className="flex-1 rounded-md border border-line px-3 py-2 text-sm" />
        <button disabled={busy || !text.trim()} className="rounded-md bg-teal px-4 text-sm font-medium text-white disabled:opacity-50">Send</button>
      </form>
    </section>
  );
}
