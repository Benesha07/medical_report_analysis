import { createContext, useContext, useEffect, useState } from "react";
import api, { setTokens } from "../lib/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!localStorage.getItem("mrs_tokens")) { setLoading(false); return; }
    api.get("/auth/profile/")
      .then(({ data }) => setUser(data))
      .catch(() => setTokens(null))
      .finally(() => setLoading(false));
  }, []);

  async function login(username, password) {
    const { data } = await api.post("/auth/login/", { username, password });
    setTokens({ access: data.access, refresh: data.refresh });
    setUser(data.user);
  }
  async function register(payload) {
    const { data } = await api.post("/auth/register/", payload);
    setTokens({ access: data.access, refresh: data.refresh });
    setUser(data.user);
  }
  function logout() { setTokens(null); setUser(null); }

  return <AuthContext.Provider value={{ user, loading, login, register, logout }}>{children}</AuthContext.Provider>;
}
export const useAuth = () => useContext(AuthContext);
