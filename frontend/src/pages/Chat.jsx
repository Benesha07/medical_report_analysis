import { useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Send } from "lucide-react";
import api from "../lib/api";
import { useToast } from "../context/ToastContext";
import { useLanguage } from "../context/LanguageContext";
import PageHeader from "../components/PageHeader";
import Disclaimer from "../components/Disclaimer";

const SUGGESTIONS = ["What is Hemoglobin?", "Why is my cholesterol high?", "What foods improve iron?", "What does ferritin mean?"];

export default function Chat() {
  const { t } = useLanguage();
  const toast = useToast();
  const [params] = useSearchParams();
  const reportId = params.get("report");
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    api.get("/chat/history/", { params: reportId ? { report_id: reportId } : {} })
      .then((r) => {
        const list = r.data.results ?? r.data;
        setMessages(list.flatMap((c) => [{ role: "user", text: c.question }, { role: "ai", text: c.answer }]));
      })
      .catch(() => toast.error("Could not load chat history."));
  }, [reportId]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, busy]);

  async function send(text) {
    const q = (text ?? input).trim();
    if (!q || busy) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", text: q }]);
    setBusy(true);
    try {
      const { data } = await api.post("/chat/", { question: q, report_id: reportId || undefined });
      setMessages((m) => [...m, { role: "ai", text: data.answer }]);
    } catch {
      toast.error("The assistant couldn't answer. Try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto flex h-[calc(100dvh-10rem)] max-w-3xl flex-col md:h-[calc(100dvh-4rem)]">
      <PageHeader title={t("chat")} subtitle={reportId ? `Answers use the results from report #${reportId}.` : "Ask about lab tests and what your results mean."} />
      <div className="flex-1 space-y-3 overflow-y-auto pb-4">
        {messages.length === 0 && (
          <div className="flex flex-wrap gap-2">
            {SUGGESTIONS.map((s) => (
              <button key={s} onClick={() => send(s)} className="rounded-full border border-[var(--color-border)] bg-[var(--color-card)] px-3.5 py-2 text-xs hover:border-[var(--color-primary)]">{s}</button>
            ))}
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            <p className={`max-w-[85%] whitespace-pre-line rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
              m.role === "user" ? "bg-[var(--color-primary)] text-white" : "border border-[var(--color-border)] bg-[var(--color-card)]"
            }`}>{m.text}</p>
          </div>
        ))}
        {busy && <p className="text-xs text-[var(--color-muted)]">Thinking…</p>}
        <div ref={endRef} />
      </div>
      <form onSubmit={(e) => { e.preventDefault(); send(); }} className="mb-3 flex gap-2">
        <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask about a test or result"
          className="flex-1 rounded-xl border border-[var(--color-border)] bg-[var(--color-card)] px-4 py-3 text-sm outline-none focus:border-[var(--color-primary)]" />
        <button disabled={busy} className="grid w-12 place-items-center rounded-xl bg-[var(--color-primary)] text-white disabled:opacity-60"><Send size={17} /></button>
      </form>
      <Disclaimer />
    </div>
  );
}
