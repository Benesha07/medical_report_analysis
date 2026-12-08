const MAP = {
  processed: ["Processed", "var(--color-status-normal)", "var(--color-status-normal-bg)"],
  processing: ["Processing", "var(--color-primary)", "var(--color-primary-light)"],
  uploaded: ["Uploaded", "var(--color-primary)", "var(--color-primary-light)"],
  failed: ["Failed", "var(--color-status-low)", "var(--color-status-low-bg)"],
};
export default function ReportStatusPill({ status }) {
  const [label, fg, bg] = MAP[status] || MAP.uploaded;
  return <span className="rounded-full px-2.5 py-1 text-xs font-semibold" style={{ color: fg, backgroundColor: bg }}>{label}</span>;
}
