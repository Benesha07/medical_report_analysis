import { useEffect, useState } from "react";
import api from "../lib/api";
import { useLanguage } from "../context/LanguageContext";
import PageHeader from "../components/PageHeader";
import Card from "../components/Card";
import { inputCls } from "../components/AuthShell";

export default function KnowledgeBase() {
  const { t } = useLanguage();
  const [q, setQ] = useState("");
  const [items, setItems] = useState([]);
  const [open, setOpen] = useState(null);
  const [next, setNext] = useState(null);

  useEffect(() => {
    const id = setTimeout(() => {
      api.get("/knowledge-base/", { params: q ? { search: q } : {} }).then((r) => {
        setItems(r.data.results);
        setNext(r.data.next ? 2 : null);
      });
    }, 200);
    return () => clearTimeout(id);
  }, [q]);

  async function loadMore() {
    const r = await api.get("/knowledge-base/", { params: { page: next, ...(q ? { search: q } : {}) } });
    setItems((prev) => [...prev, ...r.data.results]);
    setNext(r.data.next ? next + 1 : null);
  }

  const Row = ({ label, text }) => text ? (
    <div><p className="text-xs font-semibold uppercase tracking-wide text-[var(--color-muted)]">{label}</p><p className="text-sm leading-relaxed">{text}</p></div>
  ) : null;

  return (
    <div className="mx-auto max-w-4xl p-6 md:p-8">
      <PageHeader title={t("knowledgeBase")} subtitle="What each lab test measures and what high or low values can mean." />
      <input className={`${inputCls} mb-5`} placeholder="Search tests (e.g. Ferritin, Thyroid)" value={q} onChange={(e) => setQ(e.target.value)} />
      <div className="grid gap-3">
        {items.map((k) => (
          <Card key={k.id} className="cursor-pointer" >
            <button className="flex w-full items-center justify-between text-left" onClick={() => setOpen(open === k.id ? null : k.id)}>
              <div>
                <p className="font-semibold">{k.test_name}</p>
                <p className="text-xs text-[var(--color-muted)]">{k.category}</p>
              </div>
              <span className="font-mono text-xs text-[var(--color-muted)]">{k.normal_range_low}–{k.normal_range_high} {k.unit}</span>
            </button>
            {open === k.id && (
              <div className="mt-4 grid gap-3 border-t border-[var(--color-border)] pt-4">
                <Row label="In simple terms" text={k.simple_explanation} />
                <Row label="Why it matters" text={k.why_it_matters} />
                <Row label="If it's high" text={k.high_meaning} />
                <Row label="If it's low" text={k.low_meaning} />
              </div>
            )}
          </Card>
        ))}
      </div>
      {next && <button onClick={loadMore} className="mt-4 text-sm font-medium text-[var(--color-primary)]">Load more</button>}
    </div>
  );
}
