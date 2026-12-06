const BASE = "/api";

export const auth = {
  get token() { return localStorage.getItem("token"); },
  set(token, user) { localStorage.setItem("token", token); localStorage.setItem("user", JSON.stringify(user)); },
  clear() { localStorage.removeItem("token"); localStorage.removeItem("user"); },
  get user() { try { return JSON.parse(localStorage.getItem("user")); } catch { return null; } },
};

async function request(path, options = {}) {
  const res = await fetch(BASE + path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(auth.token ? { Authorization: `Bearer ${auth.token}` } : {}),
    },
  });
  if (res.status === 401 && auth.token) { auth.clear(); window.location.reload(); }
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Request failed (${res.status})`);
  }
  return res.json();
}

const post = (path, body) => request(path, { method: "POST", body: JSON.stringify(body ?? {}) });

export const api = {
  login: (email, password) => post("/auth/login", { email, password }),
  register: (name, email, password) => post("/auth/register", { name, email, password }),
  chat: (message) => post("/chat", { message }),
  agentChat: (agent, message) => post(`/agents/${agent}`, { message }),
  briefing: () => request("/briefing"),
  emails: () => request("/emails"),
  draftReply: (id) => post(`/emails/${id}/draft`),
  sendReply: (id, body) => post(`/emails/${id}/send`, { body }),
  tasks: () => request("/tasks"),
  setTaskStatus: (id, s) => request(`/tasks/${id}/status?s=${s}`, { method: "PATCH" }),
  deleteTask: (id) => request(`/tasks/${id}`, { method: "DELETE" }),
  events: () => request("/calendar"),
  deleteEvent: (id) => request(`/calendar/${id}`, { method: "DELETE" }),
  dueReminders: () => request("/reminders/due"),
  approvals: () => request("/approvals"),
  decide: (id, decision) => post(`/approvals/${id}/${decision}`),
  audit: () => request("/approvals/audit/log"),
};
