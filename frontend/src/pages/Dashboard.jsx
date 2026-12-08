import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { FileText, CheckCircle2, Loader2, AlertTriangle, UploadCloud } from "lucide-react";
import api from "../lib/api";
import { formatDate } from "../lib/utils";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";
import PageHeader from "../components/PageHeader";
import Card from "../components/Card";
import StatusBadge from "../components/StatusBadge";
import Disclaimer from "../components/Disclaimer";

function Stat({ icon: Icon, label, value, tone }) {
  return (
    <Card className="flex items-center gap-4">
      <div className="grid h-11 w-11 place-items-center rounded-xl" style={{ background: `color-mix(in srgb, ${tone} 14%, transparent)`, color: tone }}>
        <Icon size={20} />
      </div>
      <div>
        <p className="text-2xl font-semibold font-mono leading-none">{value}</p>
        <p className="mt-1 text-xs text-[var(--color-muted)]">{label}</p>
      </div>
    </Card>
  );
}

export default function Dashboard() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const [data, setData] = useState(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    api.get("/dashboard/stats/").then((r) => setData(r.data)).catch(() => setError(true));
  }, []);

  if (error) return <div className="p-8 text-sm">Could not load the dashboard. Make sure the backend is running.</div>;
  if (!data) return <div className="p-8"><Loader2 className="animate-spin text-[var(--color-primary)]" /></div>;

  return (
    <div className="mx-auto max-w-6xl p-6 md:p-8">
      <PageHeader
        title={`${t("welcomeBack")}, ${user.username}`}
        subtitle="Here's where your reports stand."
        action={
          <Link to="/upload" className="inline-flex items-center gap-2 rounded-xl bg-[var(--color-primary)] px-4 py-2.5 text-sm font-semibold text-white hover:bg-[var(--color-primary-dark)]">
            <UploadCloud size={16} /> {t("uploadCta")}
          </Link>
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Stat icon={FileText} label={t("totalReports")} value={data.total_reports} tone="var(--color-primary)" />
        <Stat icon={CheckCircle2} label={t("processed")} value={data.processed_reports} tone="var(--color-status-normal)" />
        <Stat icon={Loader2} label={t("processing")} value={data.processing_reports} tone="var(--color-muted)" />
        <Stat icon={AlertTriangle} label={t("needsAttention")} value={data.failed_reports} tone="var(--color-status-high)" />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-5">
        <Card className="lg:col-span-3">
          <h2 className="mb-4 text-base font-semibold">{t("latestReports")}</h2>
          {data.latest_reports.length === 0 ? (
            <p className="text-sm text-[var(--color-muted)]">No reports yet. Upload your first one to get a plain-language summary.</p>
          ) : (
            <ul className="divide-y divide-[var(--color-border)]">
              {data.latest_reports.map((r) => (
                <li key={r.id}>
                  <Link to={`/reports/${r.id}`} className="flex items-center justify-between gap-3 py-3 hover:opacity-80">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium">{r.report_name || r.original_filename}</p>
                      <p className="text-xs text-[var(--color-muted)]">{r.hospital_name || "—"} · {formatDate(r.uploaded_at)}</p>
                    </div>
                    <span className="rounded-full bg-[var(--color-bg)] px-2.5 py-1 text-xs capitalize text-[var(--color-muted)]">{r.status}</span>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card className="lg:col-span-2">
          <h2 className="mb-4 text-base font-semibold">{t("flaggedFindings")}</h2>
          {data.flagged_findings.length === 0 ? (
            <p className="text-sm text-[var(--color-muted)]">Nothing flagged. Values outside the normal range will appear here.</p>
          ) : (
            <ul className="space-y-3">
              {data.flagged_findings.map((f) => (
                <li key={f.test_name + f.range_status} className="flex items-center justify-between">
                  <span className="text-sm">{f.test_name}</span>
                  <span className="flex items-center gap-2">
                    <span className="font-mono text-xs text-[var(--color-muted)]">×{f.count}</span>
                    <StatusBadge status={f.range_status} />
                  </span>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>

      <div className="mt-6"><Disclaimer /></div>
    </div>
  );
}
