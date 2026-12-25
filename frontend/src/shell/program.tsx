/** Whether the program on this computer is answering. While it is not, it is asked every few seconds, and the pages load again when it is back. */
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { api, link } from "@/api/client";
import type { Health } from "@/api/shapes";
import { askAgain } from "@/api/useGet";

interface Program { there: boolean; health: Health | null }
const Context = createContext<Program>({ there: true, health: null });
export const useProgram = (): Program => useContext(Context);
/** Whether some of the language data was never fetched. */
export const isMissing = (health: Health | null): boolean => health?.parts.some(p => p.state === "missing") ?? false;
/** Set when the person goes on without the data; they are not sent back to the same page again. */
export const without = { data: false };

export function ProgramProvider({ children }: { children: ReactNode }) {
  const [there, setThere] = useState(true);
  const [health, setHealth] = useState<Health | null>(null);
  const settled = there && health !== null && health.status !== "starting";
  useEffect(() => {
    link.heard = setThere;
    return () => void (link.heard = () => {});
  }, []);
  useEffect(() => {
    if (settled) return;
    let on = true, timer = 0;
    const ask = async () => {
      const answer = await api.get("/health").catch(() => null);
      if (!on) return;
      if (answer) {
        setHealth(answer);
        if (!there) askAgain();
      }
      if (!answer || answer.status === "starting") timer = window.setTimeout(ask, 2500);
    };
    void ask();
    return () => {
      on = false;
      clearTimeout(timer);
    };
  }, [settled, there]);
  const program = useMemo(() => ({ there, health }), [there, health]);
  return <Context value={program}>{children}</Context>;
}
