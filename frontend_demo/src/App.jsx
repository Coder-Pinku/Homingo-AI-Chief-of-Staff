import { useEffect, useState } from "react";
import { AGENTS } from "./agents.js";
import { send, ping, API_BASE } from "./api.js";
import ChatPanel from "./components/ChatPanel.jsx";

export default function App() {
  const [active, setActive] = useState("chief");
  const [mock, setMock] = useState(() => {
    let saved = null;
    try { saved = localStorage.getItem("mock"); } catch {}
    if (saved !== null) return saved === "1";
    return import.meta.env.VITE_DEMO !== "0";
  });
  const [online, setOnline] = useState(null);
  const [busy, setBusy] = useState(false);
  const [chats, setChats] = useState(() => Object.fromEntries(AGENTS.map((a) => [a.id, []])));

  useEffect(() => {
    try { localStorage.setItem("mock", mock ? "1" : "0"); } catch {}
    if (!mock) ping().then(setOnline);
    else setOnline(null);
  }, [mock]);

  const agent = AGENTS.find((a) => a.id === active);

  const push = (id, msg) => setChats((c) => ({ ...c, [id]: [...c[id], msg] }));

  const handleSend = async (text) => {
    const id = active;
    push(id, { role: "user", content: text });
    setBusy(true);
    try {
      const res = await send(id, text, { mock });
      push(id, { role: "assistant", content: res.reply, intent: res.intent, agent: res.agent, data: res.data });
    } catch (err) {
      push(id, {
        role: "assistant",
        error: true,
        content: `Couldn't reach the backend at ${API_BASE} (${err.message}). Check it is running, or switch on Demo mode.`,
      });
    } finally {
      setBusy(false);
    }
  };

  const clear = () => setChats((c) => ({ ...c, [active]: [] }));

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <span className="logo">✦</span>
          <div>
            <b>Chief of Staff</b>
            <small>Personal assistant</small>
          </div>
        </div>

        <nav>
          {AGENTS.map((a) => (
            <button key={a.id} className={`nav ${a.id === active ? "on" : ""}`} onClick={() => setActive(a.id)}>
              <span className="nav-icon">{a.icon}</span>
              {a.label}
              {chats[a.id].length > 0 && <span className="count">{chats[a.id].length}</span>}
            </button>
          ))}
        </nav>

        <div className="side-foot">
          <label className="switch">
            <input type="checkbox" checked={mock} onChange={(e) => setMock(e.target.checked)} />
            <span>Demo mode (no backend)</span>
          </label>
          <div className="status">
            <i className={mock ? "dot demo" : online ? "dot ok" : online === false ? "dot bad" : "dot"} />
            {mock ? "Using sample data" : online ? "Backend connected" : online === false ? "Backend unreachable" : "Checking…"}
          </div>
        </div>
      </aside>

      <main className="main">
        <div className="topbar">
          <span>{new Date().toLocaleDateString([], { weekday: "long", month: "long", day: "numeric", year: "numeric" })}</span>
          <button className="ghost" onClick={clear} disabled={!chats[active].length}>Clear chat</button>
        </div>
        <ChatPanel key={active} agent={agent} messages={chats[active]} busy={busy} onSend={handleSend} />
      </main>
    </div>
  );
}
