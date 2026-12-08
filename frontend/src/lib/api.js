import axios from "axios";

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";
const api = axios.create({ baseURL: API_BASE_URL });

function getTokens() {
  try { return JSON.parse(localStorage.getItem("mrs_tokens") || "null"); } catch { return null; }
}
export function setTokens(tokens) {
  if (tokens) localStorage.setItem("mrs_tokens", JSON.stringify(tokens));
  else localStorage.removeItem("mrs_tokens");
}

api.interceptors.request.use((config) => {
  const tokens = getTokens();
  if (tokens?.access) config.headers.Authorization = `Bearer ${tokens.access}`;
  return config;
});

let refreshPromise = null;
api.interceptors.response.use(
  (r) => r,
  async (error) => {
    const original = error.config;
    const tokens = getTokens();
    if (error.response?.status === 401 && tokens?.refresh && !original._retry) {
      original._retry = true;
      try {
        if (!refreshPromise) {
          refreshPromise = axios
            .post(`${API_BASE_URL}/auth/token/refresh/`, { refresh: tokens.refresh })
            .finally(() => { refreshPromise = null; });
        }
        const { data } = await refreshPromise;
        setTokens({ access: data.access, refresh: data.refresh || tokens.refresh });
        original.headers.Authorization = `Bearer ${data.access}`;
        return api(original);
      } catch {
        setTokens(null);
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);

/** Pull a human-readable message out of a DRF error response. */
export function errorMessage(err, fallback = "Something went wrong. Please try again.") {
  const d = err?.response?.data;
  if (!d) return err?.message || fallback;
  if (typeof d === "string") return fallback;
  if (d.detail) return d.detail;
  const first = Object.values(d)[0];
  return Array.isArray(first) ? first[0] : String(first || fallback);
}

/** Download an authenticated file (PDF/text) as a blob. */
export async function downloadFile(path, filename) {
  const { data } = await api.get(path, { responseType: "blob" });
  const url = URL.createObjectURL(data);
  const a = document.createElement("a");
  a.href = url; a.download = filename; a.click();
  URL.revokeObjectURL(url);
}

export default api;

/** Follow DRF pagination and return every row. */
export async function fetchAll(path, params = {}) {
  let rows = [];
  let page = 1;
  while (true) {
    const { data } = await api.get(path, { params: { ...params, page } });
    if (Array.isArray(data)) return data;
    rows = rows.concat(data.results);
    if (!data.next) return rows;
    page += 1;
  }
}
