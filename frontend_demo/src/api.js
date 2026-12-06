// ---------------------------------------------------------------------------
// API client. Your notebook only contains the agent classes (no web routes),
// so the endpoint paths below are an ASSUMPTION. Change them in ENDPOINTS to
// match the FastAPI/Flask routes you expose.
//
// Each endpoint receives:   POST { user_id, message }
// and must return:          { reply, data?, intent?, agent? }
// (this is exactly what BaseAgent.result() / ChiefAgent.handle() return)
// ---------------------------------------------------------------------------
// Empty string (set by the Colab build) = same origin as the page.
const RAW = import.meta.env.VITE_API_URL;
const BASE = (RAW === undefined ? "http://localhost:8000" : RAW).replace(/\/$/, "");
const USER_ID = Number(import.meta.env.VITE_USER_ID || 1);

export const ENDPOINTS = {
  chief: "/api/chief",
  email: "/api/email",
  calendar: "/api/calendar",
  reminder: "/api/reminder",
  task: "/api/task",
};

// ---- Mock responses so the UI works with no backend running ---------------
const delay = (ms) => new Promise((r) => setTimeout(r, ms));
const state = { tasks: [], reminders: [], events: [] };

function fmt(d) {
  return d.toLocaleString([], { weekday: "short", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
}

function guessWhen(msg) {
  const m = msg.match(/(\d{1,2})(?::(\d{2}))?\s*(am|pm)?/i);
  const d = new Date();
  if (/tomorrow/i.test(msg)) d.setDate(d.getDate() + 1);
  if (!m) return null;
  let h = Number(m[1]);
  if (m[3]) h = (h % 12) + (m[3].toLowerCase() === "pm" ? 12 : 0);
  d.setHours(h, Number(m[2] || 0), 0, 0);
  return d;
}

async function mockCall(agent, message) {
  await delay(450);
  const low = message.toLowerCase();
  const wrap = (reply, data = {}, intent = agent) => ({ reply, data, intent, agent: agent === "chief" ? "chief_of_staff" : `${agent}_agent`, mock: true });

  if (agent === "chief") {
    if (/remind/.test(low)) return mockCall("reminder", message).then((r) => ({ ...r, intent: "reminder" }));
    if (/email|inbox|mail/.test(low)) return mockCall("email", message).then((r) => ({ ...r, intent: "email" }));
    if (/schedule|calendar|meeting|agenda/.test(low)) return mockCall("calendar", message).then((r) => ({ ...r, intent: "calendar" }));
    if (/task|todo|pay|bill|refund|add/.test(low)) return mockCall("task", message).then((r) => ({ ...r, intent: "task" }));
    if (/brief|morning|today/.test(low)) return wrap(`Good morning. Today is ${new Date().toLocaleDateString([], { weekday: "long", month: "long", day: "numeric" })}. You have ${state.events.length} event(s), ${state.tasks.length} open task(s) and ${state.reminders.length} reminder(s).`, {}, "briefing");
    return wrap("I can summarize your inbox, manage tasks and bills, schedule appointments, set reminders, and give you a daily briefing.", {}, "general");
  }
  if (agent === "email") {
    return wrap("You have 3 emails; 1 need attention.\n• [HIGH] Electricity bill: Please pay $50 by tomorrow.\n• [MEDIUM] Project update: Please confirm the deadline.\n\nI turned them into 2 tasks on your list.", { emails: [1, 2] });
  }
  if (agent === "calendar") {
    if (/schedule|book|set up|add/.test(low)) {
      const when = guessWhen(message);
      if (!when) return wrap("What day and time should I book it for?");
      const title = message.replace(/^(please\s+)?(schedule|book|set up|add)\s+(a|an|my)?\s*/i, "").replace(/\s*(tomorrow|today|at)?\s*\d{1,2}(:\d{2})?\s*(am|pm)?.*$/i, "").trim() || "Appointment";
      const end = new Date(when.getTime() + 60 * 60000);
      state.events.push({ title, when });
      return wrap(`Booked “${title}” on ${fmt(when)}–${end.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}.`, { event_id: state.events.length });
    }
    if (!state.events.length) return wrap("Your calendar is open for the next 7 days.");
    return wrap("Coming up:\n" + state.events.map((e) => `• ${fmt(e.when)} ${e.title}`).join("\n"));
  }
  if (agent === "reminder") {
    const when = guessWhen(message);
    if (/brief/.test(low)) return wrap(`Good morning. You have ${state.events.length} event(s) and ${state.tasks.length} open task(s).`);
    if (!when) return wrap("When should I remind you? For example: “remind me to call mum tomorrow at 6pm”.");
    const text = message.replace(/^(please\s+)?remind me\s*(to)?\s*/i, "").replace(/\s*(on|at|by|tomorrow|today|tonight)\b.*$/i, "").trim() || message;
    state.reminders.push({ text, when });
    return wrap(`I'll remind you to ${text} on ${fmt(when)}.`, { reminder_id: state.reminders.length });
  }
  if (agent === "task") {
    const amt = message.match(/\$?\s?(\d+(?:\.\d+)?)/);
    if (/\b(pay|refund)\b/.test(low)) {
      if (!amt) return wrap("How much should I pay? I need an amount before I can prepare the payment.");
      const kind = /refund/.test(low) ? "request refund" : "pay bill";
      return wrap(`I've prepared that (${kind}, $${Number(amt[1]).toFixed(2)}). Nothing is sent until you approve it in the Approvals panel.`, { approval_id: Date.now() % 1000 });
    }
    if (/\b(done|finished|complete)/.test(low)) {
      const t = state.tasks.pop();
      return wrap(t ? `Marked “${t}” as done.` : "I couldn't find a matching open task. Which one did you finish?");
    }
    if (/\b(list|show|what|priorit|my tasks)\b/.test(low) && !/add/.test(low)) {
      if (!state.tasks.length) return wrap("Your list is clear. Nothing open right now.");
      return wrap("Here's what to focus on, most urgent first:\n" + state.tasks.map((t, i) => `${i + 1}. ${t} (medium)`).join("\n"));
    }
    const title = message.replace(/^(please\s+)?(add|create|new)\s+(a\s+)?(task|todo)?\s*(to|:)?\s*/i, "").trim() || message;
    state.tasks.push(title);
    return wrap(`Added task “${title}”.`, { task_id: state.tasks.length });
  }
  return wrap("Not sure how to handle that.");
}

// ---- Public API -----------------------------------------------------------
export async function send(agent, message, { mock }) {
  if (mock) return mockCall(agent, message);
  const res = await fetch(BASE + ENDPOINTS[agent], {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id: USER_ID, message }),
  });
  if (!res.ok) throw new Error(`Server returned ${res.status}`);
  return res.json();
}

export async function ping() {
  try {
    const r = await fetch(BASE + "/health", { method: "GET" });
    return r.status < 500;
  } catch {
    return false;
  }
}

export const API_BASE = BASE;
