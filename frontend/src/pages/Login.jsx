import { useState } from "react";
import { api, auth } from "../services/api";

export default function Login({ onDone }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      const res = mode === "login"
        ? await api.login(form.email, form.password)
        : await api.register(form.name, form.email, form.password);
      auth.set(res.token, res.user);
      onDone(res.user);
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  }

  const field = "w-full rounded-md border border-line bg-white px-3 py-2.5 text-sm";
  return (
    <main className="min-h-screen grid place-items-center p-6">
      <form onSubmit={submit} className="w-full max-w-sm space-y-4">
        <h1 className="font-serif text-4xl leading-tight">Your chief of staff is ready.</h1>
        <p className="text-sm text-ink/70">Mail, money, calendar and errands in one place. Anything risky waits for your approval.</p>
        {mode === "register" && <input className={field} placeholder="Name" value={form.name} onChange={set("name")} required />}
        <input className={field} type="email" placeholder="Email" value={form.email} onChange={set("email")} required />
        <input className={field} type="password" placeholder="Password" value={form.password} onChange={set("password")} required minLength={6} />
        {error && <p role="alert" className="text-sm text-amber">{error}</p>}
        <button disabled={busy} className="w-full rounded-md bg-teal text-white py-2.5 font-medium disabled:opacity-60">
          {mode === "login" ? "Sign in" : "Create account"}
        </button>
        <button type="button" onClick={() => setMode(mode === "login" ? "register" : "login")} className="text-sm underline">
          {mode === "login" ? "New here? Create an account" : "Have an account? Sign in"}
        </button>
      </form>
    </main>
  );
}
