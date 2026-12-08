import { ShieldAlert } from "lucide-react";
import { useLanguage } from "../context/LanguageContext";

export default function Disclaimer() {
  const { t } = useLanguage();
  return (
    <div className="flex gap-3 rounded-2xl border border-[var(--color-border)] bg-[var(--color-card)] p-4 text-xs leading-relaxed text-[var(--color-muted)]">
      <ShieldAlert size={18} className="mt-0.5 shrink-0 text-[var(--color-primary)]" />
      <p>{t("disclaimer")}</p>
    </div>
  );
}
