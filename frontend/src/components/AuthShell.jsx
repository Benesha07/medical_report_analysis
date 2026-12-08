import { Stethoscope } from "lucide-react";

export default function AuthShell({ title, subtitle, children, footer }) {
  return (
    <div className="grid min-h-screen place-items-center bg-[var(--color-bg)] px-4">
      <div className="w-full max-w-sm">
        <div className="mb-6 flex items-center gap-2">
          <div className="grid h-10 w-10 place-items-center rounded-xl bg-[var(--color-primary)] text-white">
            <Stethoscope size={20} />
          </div>
          <span className="font-display text-lg font-semibold">MedReport AI</span>
        </div>
        <div className="rounded-2xl border border-[var(--color-border)] bg-[var(--color-card)] p-6 shadow-sm">
          <h1 className="text-xl font-semibold">{title}</h1>
          <p className="mt-1 mb-5 text-sm text-[var(--color-muted)]">{subtitle}</p>
          {children}
        </div>
        <div className="mt-4 text-center text-sm text-[var(--color-muted)]">{footer}</div>
      </div>
    </div>
  );
}

export const inputCls =
  "w-full rounded-xl border border-[var(--color-border)] bg-transparent px-3.5 py-2.5 text-sm outline-none focus:border-[var(--color-primary)]";
export const btnCls =
  "w-full rounded-xl bg-[var(--color-primary)] px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-[var(--color-primary-dark)] disabled:opacity-60";
