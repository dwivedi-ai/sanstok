/** What the person chose in the settings. Changes show at once and are saved in the background. */
import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { api, asProblem, type Problem } from "@/api/client";
import type { Settings, SettingsChange } from "@/api/shapes";
import { forget } from "@/api/useGet";
import { LanguageContext, type Language } from "@/text/language";

const DEFAULTS: Settings = { language: "hi", latin: false, text_size: 100, hint_speed: "normal", theme: "system", style: null, author: "", place: "", export_folder: "", started: false };
// Kept in the browser only so that the first picture has the right language and colours.
const LAST = "sanstok.look";
type Look = Pick<Settings, "language" | "latin" | "theme" | "text_size">;

interface Held {
  settings: Settings;
  /** False until the program has told the real settings. */
  known: boolean;
  change: (what: SettingsChange) => Promise<Problem | undefined>;
  dark: boolean;
}
const Context = createContext<Held | null>(null);
export function useSettings(): Held {
  const held = useContext(Context);
  if (!held) throw new Error("useSettings outside SettingsProvider");
  return held;
}

/** How many hints come before the answer: the setting "Hints before the answer". */
export const HINTS: Record<Settings["hint_speed"] & string, number> = { quick: 1, normal: 2, slow: 3 };
export const useHints = (): number => HINTS[useSettings().settings.hint_speed ?? "normal"];

function remembered(): Settings {
  try {
    return { ...DEFAULTS, ...(JSON.parse(localStorage.getItem(LAST) ?? "{}") as Partial<Look>) };
  } catch {
    return DEFAULTS;
  }
}
const night = window.matchMedia?.("(prefers-color-scheme: dark)");

export function SettingsProvider({ children }: { children: ReactNode }) {
  const [settings, setSettings] = useState(remembered);
  const [known, setKnown] = useState(false);
  const [systemDark, setSystemDark] = useState(night?.matches ?? false);
  const waiting = useRef(0);

  useEffect(() => {
    const look = () => setSystemDark(night.matches);
    night?.addEventListener("change", look);
    return () => night?.removeEventListener("change", look);
  }, []);

  useEffect(() => {
    let there = true, timer = 0;
    const load = () =>
      void api.get("/settings").then(
        page => {
          if (!there) return;
          if (!waiting.current) setSettings(page.settings);
          setKnown(true);
        },
        () => void (there && (timer = window.setTimeout(load, 3000))),
      );
    load();
    return () => {
      there = false;
      clearTimeout(timer);
    };
  }, []);

  const change = useCallback(async (what: SettingsChange) => {
    setSettings(old => ({ ...old, ...(Object.fromEntries(Object.entries(what).filter(([, v]) => v !== undefined)) as Partial<Settings>) }));
    waiting.current += 1;
    try {
      const page = await api.patch("/settings", { body: what });
      if (waiting.current === 1) setSettings(page.settings);
      forget("/settings", "/home");
    } catch (e) {
      return asProblem(e);
    } finally {
      waiting.current -= 1;
    }
  }, []);

  const dark = settings.theme === "dark" || (settings.theme === "system" && systemDark);
  useEffect(() => {
    const root = document.documentElement;
    root.lang = settings.language;
    root.dataset.theme = dark ? "dark" : "light";
    root.style.setProperty("--text-size", String(settings.text_size / 100));
    const { language, latin, theme, text_size } = settings;
    try {
      localStorage.setItem(LAST, JSON.stringify({ language, latin, theme, text_size } satisfies Look));
    } catch {
      // A browser that keeps nothing still works.
    }
  }, [settings, dark]);

  const held = useMemo(() => ({ settings, known, change, dark }), [settings, known, change, dark]);
  return (
    <Context value={held}>
      <LanguageContext value={settings.language as Language}>{children}</LanguageContext>
    </Context>
  );
}
