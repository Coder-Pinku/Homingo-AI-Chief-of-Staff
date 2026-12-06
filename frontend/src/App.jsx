import { useState } from "react";
import { auth } from "./services/api";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";

export default function App() {
  const [user, setUser] = useState(auth.token ? auth.user : null);
  return user ? <Dashboard user={user} onLogout={() => setUser(null)} /> : <Login onDone={setUser} />;
}
