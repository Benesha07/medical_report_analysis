export default function Card({ className = "", children }) {
  return (
    <div className={`rounded-2xl border border-[var(--color-border)] bg-[var(--color-card)] p-5 shadow-sm ${className}`}>
      {children}
    </div>
  );
}
