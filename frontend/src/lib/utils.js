import api from "./api";

/** "12-16" -> { low: 12, high: 16 } (nulls if it can't be parsed). */
export function parseRange(ref) {
  const m = String(ref || "").match(/(-?\d+(?:\.\d+)?)\s*-\s*(-?\d+(?:\.\d+)?)/);
  return m ? { low: parseFloat(m[1]), high: parseFloat(m[2]) } : { low: null, high: null };
}

export function formatDate(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });
}

/** Authenticated file download (JWT header can't be sent via a plain <a href>). */
export async function downloadFile(path, filename) {
  const res = await api.get(path, { responseType: "blob" });
  const url = URL.createObjectURL(res.data);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}
