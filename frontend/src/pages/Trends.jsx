import { useEffect, useState } from "react";
import { CartesianGrid, Line, LineChart, ReferenceArea, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import api from "../lib/api";
import { useLanguage } from "../context/LanguageContext";
import PageHeader from "../components/PageHeader";
import Card from "../components/Card";

const FEATURED = ["Hemoglobin", "Blood Sugar", "Cholesterol", "Creatinine"];

function TrendChart({ name, points }) {
  const [range, setRange] = useState(null);

  useEffect(() => {
    api.get("/knowledge-base/", { params: { search: name } }).then((r) => {
      const k = r.data.results.find((x) => x.test_name === name);
      if (k) setRange({ low: k.normal_range_low, high: k.normal_range_high, unit: k.unit });
    });
  }, [name]);

  return (
    <Card>
      <div className="mb-3 flex items-baseline justify-between">
        <h3 className="text-sm font-semibold">{name}</h3>
        {range && <span className="font-mono text-[11px] text-[var(--color-muted)]">normal {range.low}–{range.high} {range.unit}</span>}
      </div>
      {points.length < 2 && <p className="mb-2 text-xs text-[var(--color-muted)]">Upload another report with this test to see a trend line.</p>}
      <div className="h-52">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={points} margin={{ top: 8, right: 12, bottom: 0, left: -12 }}>
            <CartesianGrid stroke="var(--color-border)" vertical={false} />
            {range && <ReferenceArea y1={range.low} y2={range.high} fill="var(--color-status-normal)" fillOpacity={0.1} />}
            <XAxis dataKey="date" tick={{ fontSize: 11, fill: "var(--color-muted)" }} />
            <YAxis tick={{ fontSize: 11, fill: "var(--color-muted)" }} domain={["auto", "auto"]} />
            <Tooltip contentStyle={{ background: "var(--color-card)", border: "1px solid var(--color-border)", borderRadius: 12, fontSize: 12 }} />
            <Line type="monotone" dataKey="value" stroke="var(--color-primary)" strokeWidth={2.5} dot={{ r: 4 }} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

export default function Trends() {
  const { t } = useLanguage();
  const [series, setSeries] = useState(null);

  useEffect(() => {
    api.get("/reports/trends/").then((r) => setSeries(r.data));
  }, []);

  if (!series) return null;
  const featured = FEATURED.filter((n) => series[n]);
  const others = Object.keys(series).filter((n) => !FEATURED.includes(n));
  const shown = [...featured, ...others];

  return (
    <div className="mx-auto max-w-5xl p-6 md:p-8">
      <PageHeader title={t("trends")} subtitle="How your values change from report to report. The shaded band is the normal range." />
      {shown.length === 0 ? (
        <p className="text-sm text-[var(--color-muted)]">No data yet. Upload a report to start tracking your values.</p>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {shown.map((n) => <TrendChart key={n} name={n} points={series[n]} />)}
        </div>
      )}
    </div>
  );
}
