import { CheckCircle2, ArrowUpCircle, ArrowDownCircle, HelpCircle } from "lucide-react";

const CFG = {
  normal: ["Normal", CheckCircle2, "var(--color-status-normal)", "var(--color-status-normal-bg)"],
  high: ["High", ArrowUpCircle, "var(--color-status-high)", "var(--color-status-high-bg)"],
  low: ["Low", ArrowDownCircle, "var(--color-status-low)", "var(--color-status-low-bg)"],
  unknown: ["Unknown", HelpCircle, "var(--color-muted)", "var(--color-border)"],
};

export default function StatusBadge({ status }) {
  const [label, Icon, fg, bg] = CFG[status] || CFG.unknown;
  return (
    <span className="inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-semibold" style={{ color: fg, backgroundColor: bg }}>
      <Icon size={13} /> {label}
    </span>
  );
}
