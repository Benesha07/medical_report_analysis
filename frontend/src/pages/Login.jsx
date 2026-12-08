import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import AuthShell, { inputCls, btnCls } from "../components/AuthShell";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export default function Login() {
  const { login } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: "", password: "" });
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    try {
      await login(form.username, form.password);
      navigate("/");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Could not log in. Check your username/email and password.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <AuthShell
      title="Log in"
      subtitle="Use your username or email."
      footer={<>New here? <Link to="/register" className="font-medium text-[var(--color-primary)]">Create an account</Link></>}
    >
      <form onSubmit={submit} className="space-y-3">
        <input className={inputCls} placeholder="Username or email" value={form.username}
          onChange={(e) => setForm({ ...form, username: e.target.value })} required />
        <input className={inputCls} type="password" placeholder="Password" value={form.password}
          onChange={(e) => setForm({ ...form, password: e.target.value })} required />
        <div className="text-right text-xs">
          <Link to="/forgot-password" className="text-[var(--color-primary)]">Forgot password?</Link>
        </div>
        <button className={btnCls} disabled={busy}>{busy ? "Logging in…" : "Log in"}</button>
      </form>
    </AuthShell>
  );
}
