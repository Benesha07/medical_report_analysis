import { createContext, useContext, useMemo, useState } from "react";
import { translations } from "../i18n";

const LanguageContext = createContext(null);

export function LanguageProvider({ children }) {
  const [lang, setLang] = useState(() => localStorage.getItem("mrs_lang") || "en");
  const setLanguage = (next) => { localStorage.setItem("mrs_lang", next); setLang(next); };
  const t = useMemo(() => {
    const dict = translations[lang] || translations.en;
    return (key) => dict[key] || translations.en[key] || key;
  }, [lang]);
  return <LanguageContext.Provider value={{ lang, setLanguage, t }}>{children}</LanguageContext.Provider>;
}
export const useLanguage = () => useContext(LanguageContext);
