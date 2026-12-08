import { useState } from "react";
import { Link } from "react-router-dom";
import AuthShell, { inputCls, btnCls } from "../components/AuthShell";
import api from "../lib/api";
import { useToast } from "../context/ToastContext";

export default function ForgotPassword() {
  const toast = useToast();
  const [email, setEmail] = useState("");
  const [token, setToken] = useState("");
  const [password, setPassword] = useState("");
  const [step, setStep] = useState("request");
  const [busy, setBusy] = useState(false);

  async function request(e) {
    e.preventDefault();
    setBusy(true);
    try {
      await api.post("/auth/forgot-password/", { email });
      toast.info("If that email exists, a reset token has been sent.");
      setStep("reset");
    } catch {
      toast.error("Could not send the reset email. Try again.");
    } finally {
      setBusy(false);
    }
  }

  async function reset(e) {
    e.preventDefault();
    setBusy(true);
    try {
      await api.post("/auth/reset-password/", { token, new_password: password });
      toast.success("Password updated. You can log in now.");
      setStep("done");
    } catch (err) {
      toast.error(err.response?.data?.detail || "That token is invalid or expired.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <AuthShell
      title="Reset password"
      subtitle={step === "request" ? "We'll email you a reset token." : "Enter the token from your email."}
      footer={<Link to="/login" className="font-medium text-[var(--color-primary)]">Back to log in</Link>}
    >
      {step === "request" && (
        <form onSubmit={request} className="space-y-3">
          <input className={inputCls} type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <button className={btnCls} disabled={busy}>Send reset token</button>
        </form>
      )}
      {step === "reset" && (
        <form onSubmit={reset} className="space-y-3">
          <input className={inputCls} placeholder="Reset token" value={token} onChange={(e) => setToken(e.target.value)} required />
          <input className={inputCls} type="password" placeholder="New password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          <button className={btnCls} disabled={busy}>Update password</button>
        </form>
      )}
      {step === "done" && <p className="text-sm">Your password has been updated.</p>}
    </AuthShell>
  );
}
