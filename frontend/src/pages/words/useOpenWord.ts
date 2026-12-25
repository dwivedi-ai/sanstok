/** Everything the panel knows about the word it shows: how it was read, its entry, and the form that is chosen now. */
import { useEffect, useMemo, useState } from "react";
import { api, asProblem, isAborted, type Problem } from "@/api/client";
import type { Form, LineSentence, WordPanel } from "@/api/shapes";
import { useGet, type Loaded } from "@/api/useGet";
import { asSa, formOf, piecesAt, wished, type Meaning, type Piece } from "./find";
import type { WordRef } from "@/word/word";

/** The word that was clicked and what the person has picked about it since. */
export interface Picked {
  ref: WordRef;
  /** For a place that can be read in several ways, or holds several joined words. */
  way: number;
  piece: number;
  /** A place in the piece's `meanings`; null for the likeliest. */
  meaning: number | null;
  /** The form picked from the tiles or a table; undefined for the one in the text. */
  form?: Form;
}
export const pick = (ref: WordRef): Picked => ({ ref, way: 0, piece: 0, meaning: null });

export interface OpenWord {
  picked: Picked;
  ways: Piece[][];
  piece?: Piece;
  meaning?: Meaning;
  /** The place of `meaning` among those of the piece; -1 where the page knew better than the reader. */
  at: number;
  id?: string;
  panel: Loaded<WordPanel>;
  /** The form in the text; null when the word is only named, as गम् in a list of words. */
  own: Form | null;
  /** The form chosen now: `own`, or the one picked since, or the first of the word's forms. */
  form?: Form;
  looking: boolean;
  problem?: Problem;
  retry: () => void;
}

const read = new Map<string, LineSentence[]>();
/** Reads the whole sentence, so that the word is understood from its neighbours. Null while it is read or when that fails. */
function useLine(line: string | undefined): { sentences: LineSentence[] | null; failed: boolean } {
  const [state, setState] = useState<{ line?: string; failed: boolean }>({ failed: false });
  useEffect(() => {
    if (line === undefined || read.has(line)) return;
    const stop = new AbortController();
    api.post("/read/words", { body: { text: line }, signal: stop.signal }).then(
      answer => {
        if (read.size > 40) read.clear();
        read.set(line, answer.sentences);
        setState({ line, failed: false });
      },
      (e: unknown) => void (!isAborted(e) && setState({ line, failed: true })),
    );
    return () => stop.abort();
  }, [line]);
  return { sentences: line === undefined ? null : (read.get(line) ?? null), failed: state.failed && state.line === line };
}

export function useOpenWord(picked: Picked): OpenWord {
  const { ref } = picked;
  const known = useGet(ref.id ? "/words/{entry_id}" : null, { path: { entry_id: ref.id } });
  // An entry that is only named needs no reading: its text is the basic form.
  const named = !!ref.id && ref.line === undefined && !ref.features && known.data?.entry.lemma.deva === ref.text;
  const waits = !!ref.id && ref.line === undefined && !ref.features && known.loading;
  const line = useLine(named || waits ? undefined : ref.line);
  const alone = !named && !waits && (ref.line === undefined || line.failed || (line.sentences !== null && !line.sentences.length));
  const found = useGet(alone && ref.text ? "/words/find" : null, { query: { q: ref.text } });

  const ways = useMemo(() => {
    if (line.sentences?.length) {
      const start = ref.at ?? 0;
      return piecesAt(line.sentences, start, start + [...ref.text].length);
    }
    return found.data ? piecesAt(found.data.sentences, 0, Infinity) : [];
  }, [line.sentences, found.data, ref.at, ref.text]);

  const pieces = ways[picked.way] ?? [];
  // With an id, the piece that has it: of नास्ति the page may mean अस्ति.
  const meant = ref.id ? pieces.findIndex(p => wished(p.meanings, ref) >= 0) : 0;
  const piece = pieces[picked.piece || Math.max(meant, 0)];
  const at = picked.meaning ?? (piece ? wished(piece.meanings, picked.piece ? {} : ref) : -1);
  const meaning = piece?.meanings[at];
  const id = meaning?.id ?? (at < 0 || !piece ? ref.id : undefined);
  const panel = useGet(id ? "/words/{entry_id}" : null, { path: { entry_id: id } });

  const own = useMemo(() => {
    if (named) return null;
    if (meaning) return formOf(piece!.text, meaning.features);
    return formOf(piece?.text ?? asSa(ref.text), ref.features);
  }, [named, meaning, piece, ref]);
  const form = picked.form ?? own ?? panel.data?.family.transformations[0]?.sample;

  const looking = waits || (!named && !piece && (alone ? found.loading : !line.sentences && !line.failed) && !(id && panel.data));
  return { picked, ways, piece, meaning, at, id, panel, own, form, looking, problem: found.problem ? asProblem(found.problem) : undefined, retry: found.reload };
}
