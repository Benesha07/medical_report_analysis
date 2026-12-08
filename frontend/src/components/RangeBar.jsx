const COLORS = {
  normal: "var(--color-status-normal)", high: "var(--color-status-high)",
  low: "var(--color-status-low)", unknown: "var(--color-muted)",
};

/**
 * The product's signature visual: a track with the normal band shaded and a
 * marker where the patient's value sits. Answers "where does my number fall?"
 */
export default function RangeBar({ value, low, high, unit, status = "unknown", compact = false }) {
  const ok = typeof low === "number" && typeof high === "number" && high > low && typeof value === "number";
  if (!ok) {
    return <span className="font-mono text-xs text-[var(--color-muted)]">{value ?? "—"} {unit}</span>;
  }
  const pad = (high - low) * 0.6;
  const min = low - pad, max = high + pad;
  const pct = (v) => Math.min(100, Math.max(0, ((v - min) / (max - min)) * 100));
  const start = pct(low), end = pct(high), at = pct(value);

  return (
    <div className={compact ? "w-28" : "w-full max-w-xs"} role="img"
         aria-label={`${value} ${unit}, ${status}; normal range ${low} to ${high}`}>
      <div className="relative h-2 rounded-full bg-[var(--color-border)]">
        <div className="absolute h-2 rounded-full" style={{
          left: `${start}%`, width: `${end - start}%`, background: "var(--color-status-normal-bg)",
          border: "1px solid color-mix(in srgb, var(--color-status-normal) 45%, transparent)",
        }} />
        <div className="absolute top-1/2 h-3.5 w-3.5 rounded-full ring-2 ring-[var(--color-card)] transition-[left] duration-500"
             style={{ left: `${at}%`, transform: "translate(-50%, -50%)", background: COLORS[status] }} />
      </div>
      {!compact && (
        <div className="mt-1 flex justify-between font-mono text-[10.5px] text-[var(--color-muted)]">
          <span>{low}</span><span>{high} {unit}</span>
        </div>
      )}
    </div>
  );
}
