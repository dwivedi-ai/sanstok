/** The open piece: saved when the person rests, when the page is hidden and when it is left. */
import { useCallback, useEffect, useState, useSyncExternalStore } from "react";
import { useLocation } from "wouter";
import { forget } from "@/api/useGet";
import { useProgram } from "@/shell/program";
import type { Saver, SaveState, Written } from "./saver";

/** The last save of a piece that was left. The next piece waits for it, so that it never opens an older text. */
export const leaving = { done: Promise.resolve() };

export interface Draft {
  state: SaveState;
  title: string;
  kind: Written["kind"];
  change: (what: Partial<Written>) => void;
}
export function useDraft(saver: Saver): Draft {
  const state = useSyncExternalStore(saver.subscribe, () => saver.state);
  const [{ title, kind }, setShown] = useState(saver.now), { there } = useProgram();
  const [, go] = useLocation(), id = saver.piece?.id;
  const change = useCallback((what: Partial<Written>) => {
    saver.change(what);
    if (what.title !== undefined || what.kind !== undefined) setShown(saver.now);
  }, [saver]);

  // A new draft gets its address with its first save.
  useEffect(() => {
    if (id && location.pathname !== `/write/${id}`) go(`/write/${id}`, { replace: true });
  }, [id, go]);
  useEffect(() => {
    if (there) void saver.save();
  }, [there, saver]);
  useEffect(() => {
    saver.open();
    const hidden = () => document.visibilityState === "hidden" && void saver.save(true), hide = () => void saver.save(true);
    document.addEventListener("visibilitychange", hidden);
    addEventListener("pagehide", hide);
    return () => {
      document.removeEventListener("visibilitychange", hidden);
      removeEventListener("pagehide", hide);
      leaving.done = saver.close().then(() => forget("/pieces", "/home", "/progress", "/samples"));
    };
  }, [saver]);
  return { state, title, kind, change };
}
