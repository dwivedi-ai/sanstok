/** Changes to the details of a piece that are not saved yet. They stay in the browser until they are, also when the page is left. */
import { useEffect, useRef, useState } from "react";
import { api, asProblem, type Problem } from "@/api/client";
import { changed } from "@/api/pieces";
import type { Gloss, Piece } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { detailsOf, FIELDS, merge, real, type Changes, type Details, type Field } from "./merge";

interface Kept { base: Details; mine: Changes }
const key = (id: string) => `sanstok.details.${id}`;
function read(id: string): Kept | null {
  try {
    const kept = JSON.parse(localStorage.getItem(key(id)) ?? "null") as Partial<Kept> | null;
    return kept?.base && kept.mine && FIELDS.every(f => kept.base![f] !== undefined) ? (kept as Kept) : null;
  } catch {
    return null;
  }
}
/** False when the browser keeps nothing. */
function write(id: string, kept: Kept | null): boolean {
  try {
    if (kept) localStorage.setItem(key(id), JSON.stringify(kept));
    else localStorage.removeItem(key(id));
    return true;
  } catch {
    return false;
  }
}
/** The details of a piece that were typed and not saved. */
export function unsavedIn(id: string): Field[] {
  const kept = read(id);
  return kept ? real(kept.base, kept.mine) : [];
}

/** A word typed here has no spelling of the program's own yet. Where the letters leave a doubt it stays as it was typed. */
async function spelled(gloss: Gloss): Promise<Gloss> {
  const typed = gloss.word.deva.trim();
  if (gloss.word.slp1 || !typed) return gloss;
  const { script, readings } = await api.get("/text/readings", { query: { q: typed } });
  return { ...gloss, word: (script !== "plain" && readings[0]) || { ...gloss.word, deva: typed } };
}

export interface Clash { theirs: Piece; fields: Field[] }
export type SaveState = { at: "saved" | "unsaved" | "saving" } | { at: "failed"; problem: Problem } | { at: "clash"; clash: Clash };

export function useDetails(id: string) {
  const loaded = useGet("/pieces/{piece_id}", { path: { piece_id: id } }), piece = loaded.data;
  const [kept, setKept] = useState(() => read(id));
  // What was there already when the page was opened is pointed out.
  const [found, setFound] = useState(() => unsavedIn(id).length > 0);
  const [busy, setBusy] = useState(false), [problem, setProblem] = useState<Problem>(), [clash, setClash] = useState<Clash>();
  const latest = useRef(kept), stored = useRef(true);

  const put = (next: Kept | null) => {
    latest.current = next;
    stored.current = write(id, next);
    setKept(next);
  };
  const dirty = !!kept && real(kept.base, kept.mine).length > 0;
  useEffect(() => {
    const warn = (e: BeforeUnloadEvent) => dirty && !stored.current && e.preventDefault();
    addEventListener("beforeunload", warn);
    return () => removeEventListener("beforeunload", warn);
  }, [dirty]);

  const change = (what: Changes) => {
    if (!piece) return;
    const base = latest.current?.base ?? detailsOf(piece), mine = { ...latest.current?.mine, ...what };
    put({ base, mine });
    setProblem(undefined);
  };
  const discard = () => {
    put(null);
    setFound(false);
    setClash(undefined);
    setProblem(undefined);
  };

  /** Sends the piece as it is now with the changes made here. True when it is saved. */
  const save = async (): Promise<boolean> => {
    if (busy || !latest.current) return !busy;
    setBusy(true);
    setProblem(undefined);
    setClash(undefined);
    try {
      for (let tries = 0; ; tries++) {
        const sent: Kept = latest.current;
        const mine: Changes = sent.mine.glosses ? { ...sent.mine, glosses: await Promise.all(sent.mine.glosses.map(spelled)) } : sent.mine;
        const theirs = await api.get("/pieces/{piece_id}", { path: { piece_id: id } });
        const { piece: next, clashes } = merge(sent.base, mine, theirs);
        if (clashes.length) {
          setClash({ theirs, fields: clashes });
          return false;
        }
        try {
          const now = await api.put("/pieces/{piece_id}", { path: { piece_id: id }, body: next });
          // What was typed while it was being sent is still to be saved.
          const later = latest.current?.mine ?? {}, base = detailsOf(now);
          const rest = Object.fromEntries(FIELDS.filter(f => later[f] !== sent.mine[f]).map(f => [f, later[f]])) as Changes;
          put(real(base, rest).length ? { base, mine: rest } : null);
          setFound(false);
          changed(now);
          return true;
        } catch (e) {
          if (asProblem(e).code !== "piece.changed_elsewhere" || tries > 2) throw e;
        }
      }
    } catch (e) {
      setProblem(asProblem(e));
      return false;
    } finally {
      setBusy(false);
    }
  };
  /** After a clash the person has decided: the piece as it is now is the new beginning, with these values in it. */
  const settle = (chosen: Changes) => {
    if (!clash || !latest.current) return Promise.resolve(false);
    put({ base: detailsOf(clash.theirs), mine: { ...latest.current.mine, ...chosen } });
    return save();
  };

  const state: SaveState = busy ? { at: "saving" } : clash ? { at: "clash", clash } : problem ? { at: "failed", problem } : { at: dirty ? "unsaved" : "saved" };
  return { loaded, shown: piece && { ...piece, ...kept?.mine }, mine: kept?.mine ?? {}, state, dirty, found: found && dirty, change, save, settle, discard };
}
export type EditedDetails = ReturnType<typeof useDetails>;
