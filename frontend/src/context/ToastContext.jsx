import { createContext, useCallback, useContext, useState } from "react";
import { CheckCircle2, XCircle, Info, X } from "lucide-react";

const ToastContext = createContext(null);
let nextId = 0;
const ICONS = { success: CheckCircle2, error: XCircle, info: Info };
const COLORS = { success: "var(--color-status-normal)", error: "var(--color-status-low)", info: "var(--color-primary)" };

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([]);
  const remove = useCallback((id) => setToasts((p) => p.filter((t) => t.id !== id)), []);
  const push = useCallback((message, type) => {
    const id = ++nextId;
    setToasts((p) => [...p, { id, message, type }]);
    setTimeout(() => remove(id), 4500);
  }, [remove]);
  const toast = { success: (m) => push(m, "success"), error: (m) => push(m, "error"), info: (m) => push(m, "info") };

  return (
    <ToastContext.Provider value={toast}>
      {children}
      <div className="fixed bottom-5 right-5 z-50 flex w-80 max-w-[90vw] flex-col gap-2" role="status" aria-live="polite">
        {toasts.map((t) => {
          const Icon = ICONS[t.type];
          return (
            <div key={t.id} className="flex items-start gap-2.5 rounded-xl border border-[var(--color-border)] bg-[var(--color-card)] px-4 py-3 text-sm shadow-lg animate-[fadeIn_.2s_ease-out]">
              <Icon size={18} className="mt-0.5 shrink-0" style={{ color: COLORS[t.type] }} />
              <p className="flex-1 leading-snug">{t.message}</p>
              <button onClick={() => remove(t.id)} aria-label="Dismiss" className="text-[var(--color-muted)]"><X size={15} /></button>
            </div>
          );
        })}
      </div>
    </ToastContext.Provider>
  );
}
export const useToast = () => useContext(ToastContext);
