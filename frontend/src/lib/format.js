/** "12-16" -> { low: 12, high: 16 } */
export function parseRange(str) {
  if (!str) return { low: null, high: null };
  const m = String(str).match(/(-?\d+(?:\.\d+)?)\s*-\s*(-?\d+(?:\.\d+)?)/);
  return m ? { low: parseFloat(m[1]), high: parseFloat(m[2]) } : { low: null, high: null };
}
export const fmtDate = (iso) =>
  iso ? new Date(iso).toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" }) : "—";
