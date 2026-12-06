import { useEffect, useRef, useState } from "react";

export default function ChatPanel({ agent, messages, busy, onSend }) {
  const [text, setText] = useState("");
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, busy]);

  const submit = (e) => {
    e?.preventDefault();
    const t = text.trim();
    if (!t || busy) return;
    setText("");
    onSend(t);
  };

  return (
    <section className="panel">
      <header className="panel-head">
        <div className="panel-icon">{agent.icon}</div>
        <div>
          <h2>{agent.title}</h2>
          <p>{agent.blurb}</p>
        </div>
      </header>

      <div className="chips">
        {agent.chips.map((c) => (
          <button key={c} className="chip" disabled={busy} onClick={() => onSend(c)}>
            {c}
          </button>
        ))}
      </div>

      <div className="messages">
        {messages.length === 0 && <div className="empty">Nothing here yet. Try a suggestion above or type below.</div>}
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role} ${m.error ? "error" : ""}`}>
            <div className="bubble">{m.content}</div>
            {m.role === "assistant" && !m.error && (m.intent || m.data?.approval_id) && (
              <div className="meta">
                {m.agent && <span className="tag">{m.agent}</span>}
                {m.intent && <span className="tag soft">intent: {m.intent}</span>}
                {m.data?.conflict && <span className="tag warn">conflict</span>}
                {m.data?.approval_id && <span className="tag warn">awaiting approval #{m.data.approval_id}</span>}
              </div>
            )}
          </div>
        ))}
        {busy && (
          <div className="msg assistant">
            <div className="bubble typing"><i /><i /><i /></div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <form className="composer" onSubmit={submit}>
        <input value={text} onChange={(e) => setText(e.target.value)} placeholder={agent.placeholder} autoFocus />
        <button type="submit" disabled={busy || !text.trim()}>Send</button>
      </form>
    </section>
  );
}
