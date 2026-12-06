import { useState, useRef, useEffect } from "react";
import { api } from "../services/api";

const SUGGESTIONS = ["Summarize my emails", "What should I do first?", "Schedule dentist tomorrow at 3pm", "Pay 84.50 electricity bill"];

export default function Chat({ onChange }) {
  const [msgs, setMsgs] = useState([{ role: "assistant", text: "Tell me what you need. I can read your inbox, plan your day, book things and prepare payments for your approval." }]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const box = useRef(null);
  // scroll only the chat box, never the whole page
  useEffect(() => { if (box.current) box.current.scrollTop = box.current.scrollHeight; }, [msgs, busy]);

  async function send(text) {
    if (!text.trim() || busy) return;
    setMsgs((m) => [...m, { role: "user", text }]);
    setInput(""); setBusy(true);
    try {
      const r = await api.chat(text);
      setMsgs((m) => [...m, { role: "assistant", text: r.reply, agent: r.agent }]);
      onChange?.();
    } catch (e) {
      setMsgs((m) => [...m, { role: "assistant", text: `Something went wrong: ${e.message}` }]);
    } finally { setBusy(false); }
  }

  return (
    <section aria-label="Chat with your chief of staff" className="flex h-full flex-col bg-white border border-line rounded-lg">
      <div ref={box} className="flex-1 overflow-y-auto p-4 space-y-3" aria-live="polite">
        {msgs.map((m, i) => (
          <div key={i} className={m.role === "user" ? "flex justify-end" : ""}>
            <div className={`max-w-[88%] whitespace-pre-wrap rounded-lg px-3 py-2 text-sm leading-relaxed ${m.role === "user" ? "bg-teal text-white" : "bg-paper"}`}>
              {m.text}
              {m.agent && <div className="mt-1 text-xs text-ink/50">via {m.agent.replace("_", " ")}</div>}
            </div>
          </div>
        ))}
        {busy && <div className="text-sm text-ink/50">Working on it…</div>}
      </div>
      <div className="border-t border-line p-3 space-y-2">
        <div className="flex flex-wrap gap-1.5">
          {SUGGESTIONS.map((s) => (
            <button key={s} onClick={() => send(s)} className="rounded-full border border-line px-2.5 py-1 text-xs hover:bg-tealsoft">{s}</button>
          ))}
        </div>
        <form onSubmit={(e) => { e.preventDefault(); send(input); }} className="flex gap-2">
          <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask or give an instruction"
                 className="flex-1 rounded-md border border-line px-3 py-2 text-sm" aria-label="Message" />
          <button disabled={busy} className="rounded-md bg-teal px-4 text-sm font-medium text-white disabled:opacity-60">Send</button>
        </form>
      </div>
    </section>
  );
}
