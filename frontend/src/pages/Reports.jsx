import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Search } from "lucide-react";
import api from "../lib/api";
import { formatDate } from "../lib/utils";
import { useLanguage } from "../context/LanguageContext";
import PageHeader from "../components/PageHeader";
import Card from "../components/Card";
import { inputCls } from "../components/AuthShell";

export default function Reports() {
  const { t } = useLanguage();
  const [filters, setFilters] = useState({ search: "", hospital: "", test: "", date_from: "", date_to: "" });
  const [reports, setReports] = useState(null);

  useEffect(() => {
    const params = Object.fromEntries(Object.entries(filters).filter(([, v]) => v));
    const id = setTimeout(() => {
      api.get("/reports/", { params }).then((r) => setReports(r.data.results));
    }, 250);
    return () => clearTimeout(id);
  }, [filters]);

  const set = (k) => (e) => setFilters({ ...filters, [k]: e.target.value });

  return (
    <div className="mx-auto max-w-5xl p-6 md:p-8">
      <PageHeader title={t("reports")} subtitle="Search by report name, hospital, test or date." />
      <Card className="mb-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        <div className="relative lg:col-span-2">
          <Search size={15} className="absolute left-3 top-3 text-[var(--color-muted)]" />
          <input className={`${inputCls} pl-9`} placeholder="Report name" value={filters.search} onChange={set("search")} />
        </div>
        <input className={inputCls} placeholder="Hospital" value={filters.hospital} onChange={set("hospital")} />
        <input className={inputCls} placeholder="Test (e.g. Ferritin)" value={filters.test} onChange={set("test")} />
        <div className="flex gap-2">
          <input className={inputCls} type="date" value={filters.date_from} onChange={set("date_from")} title="From" />
          <input className={inputCls} type="date" value={filters.date_to} onChange={set("date_to")} title="To" />
        </div>
      </Card>

      {!reports ? null : reports.length === 0 ? (
        <p className="text-sm text-[var(--color-muted)]">No reports match these filters.</p>
      ) : (
        <div className="grid gap-3">
          {reports.map((r) => (
            <Link key={r.id} to={`/reports/${r.id}`}>
              <Card className="flex items-center justify-between gap-4 transition hover:border-[var(--color-primary)]">
                <div className="min-w-0">
                  <p className="truncate font-medium">{r.report_name || r.original_filename}</p>
                  <p className="text-xs text-[var(--color-muted)]">{r.hospital_name || "No hospital"} · {formatDate(r.report_date || r.uploaded_at)}</p>
                </div>
                <span className="rounded-full bg-[var(--color-bg)] px-2.5 py-1 text-xs capitalize text-[var(--color-muted)]">{r.status}</span>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
