import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { LayoutDashboard, UploadCloud, FileText, TrendingUp, BookOpen, MessageCircle, Moon, Sun, LogOut, Stethoscope } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import { useLanguage } from "../context/LanguageContext";
import { LANGUAGES } from "../i18n";

const NAV = [
  { to: "/", key: "dashboard", icon: LayoutDashboard, end: true },
  { to: "/upload", key: "upload", icon: UploadCloud },
  { to: "/reports", key: "reports", icon: FileText },
  { to: "/trends", key: "trends", icon: TrendingUp },
  { to: "/knowledge-base", key: "knowledgeBase", icon: BookOpen },
  { to: "/chat", key: "chat", icon: MessageCircle },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const { dark, toggle } = useTheme();
  const { t, lang, setLanguage } = useLanguage();
  const navigate = useNavigate();
  const handleLogout = () => { logout(); navigate("/login"); };

  const link = ({ isActive }) =>
    `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors ${
      isActive ? "bg-[var(--color-primary-light)] text-[var(--color-primary)]"
               : "text-[var(--color-muted)] hover:bg-[var(--color-bg)] hover:text-[var(--color-secondary)]"}`;

  return (
    <div className="flex min-h-screen">
      <aside className="sticky top-0 hidden h-screen w-64 shrink-0 flex-col border-r border-[var(--color-border)] bg-[var(--color-card)] px-4 py-6 md:flex">
        <div className="mb-8 flex items-center gap-2.5 px-2">
          <div className="grid h-9 w-9 place-items-center rounded-xl bg-[var(--color-primary)] text-white"><Stethoscope size={19} /></div>
          <div>
            <p className="font-display text-[15px] font-semibold leading-none">MedReport AI</p>
            <p className="mt-0.5 text-[11px] text-[var(--color-muted)]">Lab report summarizer</p>
          </div>
        </div>
        <nav className="flex-1 space-y-1">
          {NAV.map(({ to, key, icon: Icon, end }) => (
            <NavLink key={to} to={to} end={end} className={link}><Icon size={18} />{t(key)}</NavLink>
          ))}
        </nav>
        <div className="space-y-3 border-t border-[var(--color-border)] pt-4">
          <select value={lang} onChange={(e) => setLanguage(e.target.value)} aria-label="Language"
                  className="w-full rounded-lg border border-[var(--color-border)] bg-transparent px-2 py-1.5 text-xs">
            {Object.entries(LANGUAGES).map(([c, l]) => <option key={c} value={c}>{l}</option>)}
          </select>
          <button onClick={toggle} className="flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-xs text-[var(--color-muted)] hover:text-[var(--color-secondary)]">
            {dark ? <Sun size={15} /> : <Moon size={15} />}{dark ? "Light mode" : "Dark mode"}
          </button>
          <div className="flex items-center gap-2 px-1">
            <div className="grid h-8 w-8 place-items-center rounded-full bg-[var(--color-primary-light)] text-xs font-semibold text-[var(--color-primary)]">
              {user?.username?.[0]?.toUpperCase()}
            </div>
            <p className="min-w-0 flex-1 truncate text-xs font-medium">{user?.username}</p>
            <button onClick={handleLogout} title={t("logout")} aria-label={t("logout")} className="text-[var(--color-muted)] hover:text-[var(--color-status-low)]"><LogOut size={16} /></button>
          </div>
        </div>
      </aside>

      <div className="min-w-0 flex-1 pb-20 md:pb-0">
        <header className="flex items-center justify-between border-b border-[var(--color-border)] bg-[var(--color-card)] px-4 py-3 md:hidden">
          <div className="flex items-center gap-2 font-display font-semibold"><Stethoscope size={18} className="text-[var(--color-primary)]" />MedReport AI</div>
          <div className="flex items-center gap-3">
            <select value={lang} onChange={(e) => setLanguage(e.target.value)} aria-label="Language" className="rounded-md border border-[var(--color-border)] bg-transparent px-1.5 py-1 text-xs">
              {Object.entries(LANGUAGES).map(([c, l]) => <option key={c} value={c}>{l}</option>)}
            </select>
            <button onClick={toggle} aria-label="Toggle dark mode">{dark ? <Sun size={18} /> : <Moon size={18} />}</button>
            <button onClick={handleLogout} aria-label={t("logout")}><LogOut size={18} /></button>
          </div>
        </header>
        <main className="mx-auto max-w-6xl px-4 py-6 md:px-8 md:py-8"><Outlet /></main>
      </div>

      <nav className="fixed inset-x-0 bottom-0 z-40 flex justify-around border-t border-[var(--color-border)] bg-[var(--color-card)] py-2 md:hidden">
        {NAV.map(({ to, key, icon: Icon, end }) => (
          <NavLink key={to} to={to} end={end} aria-label={t(key)}
            className={({ isActive }) => `rounded-lg p-2 ${isActive ? "text-[var(--color-primary)]" : "text-[var(--color-muted)]"}`}>
            <Icon size={21} />
          </NavLink>
        ))}
      </nav>
    </div>
  );
}
