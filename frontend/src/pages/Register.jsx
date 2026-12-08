import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import AuthShell, { inputCls, btnCls } from "../components/AuthShell";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

function firstError(data) {
  if (!data) return "Could not create the account.";
  const v = Object.values(data)[0];
  return Array.isArray(v) ? v[0] : String(v);
}

export default function Register() {
  const { register } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    try {
      await register(form);
      toast.success("Account created. Check your email to verify it.");
      navigate("/");
    } catch (err) {
      toast.error(firstError(err.response?.data));
    } finally {
      setBusy(false);
    }
  }

  return (
    <AuthShell
      title="Create your account"
      subtitle="Upload reports and get plain-language summaries."
      footer={<>Already registered? <Link to="/login" className="font-medium text-[var(--color-primary)]">Log in</Link></>}
    >
      <form onSubmit={submit} className="space-y-3">
        <input className={inputCls} placeholder="Username" value={form.username}
          onChange={(e) => setForm({ ...form, username: e.target.value })} required />
        <input className={inputCls} type="email" placeholder="Email" value={form.email}
          onChange={(e) => setForm({ ...form, email: e.target.value })} required />
        <input className={inputCls} type="password" placeholder="Password (8+ characters)" value={form.password}
          onChange={(e) => setForm({ ...form, password: e.target.value })} required />
        <button className={btnCls} disabled={busy}>{busy ? "Creating…" : "Create account"}</button>
      </form>
    </AuthShell>
  );
}
