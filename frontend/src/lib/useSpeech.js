import { useEffect, useState } from "react";

/** Browser text-to-speech for reading the AI summary aloud. */
export function useSpeech(locale) {
  const [speaking, setSpeaking] = useState(false);
  const supported = typeof window !== "undefined" && "speechSynthesis" in window;

  useEffect(() => () => { if (supported) window.speechSynthesis.cancel(); }, [supported]);

  function speak(text) {
    if (!supported) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = locale;
    u.onend = () => setSpeaking(false);
    u.onerror = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(u);
  }
  function stop() { if (supported) window.speechSynthesis.cancel(); setSpeaking(false); }
  return { speak, stop, speaking, supported };
}
