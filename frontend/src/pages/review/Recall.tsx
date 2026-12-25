/** A word alone: first one remembers, then looks, then says for oneself how it was. */
import { useEffect, useRef, useState, type FormEvent } from "react";
import { api, asProblem, type Problem } from "@/api/client";
import type { ExerciseCard } from "@/api/shapes";
import { useKeys } from "@/pages/learn/exercise/keys";
import { Button, IconButton } from "@/parts/Button";
import { useCopy } from "@/parts/Copy";
import { Notice } from "@/parts/Notice";
import { LotusRule } from "@/parts/Ornament";
import { Latin, SanskritWord } from "@/parts/Sanskrit";
import { useTell } from "@/parts/Toast";
import { useSettings } from "@/settings/settings";
import { iast } from "@/text/iast";
import { useSay } from "@/text/language";
import css from "./Review.module.css";

interface RecallProps {
  card: ExerciseCard;
  word: string;
  origin: string;
  place: { at: number; all: number };
  arrived: boolean;
  /** Writes down whether it was remembered, and goes on. */
  onJudge: (knew: boolean) => Promise<void>;
}
export function Recall({ card, word, origin, place, arrived, onJudge }: RecallProps) {
  const say = useSay(), { settings } = useSettings(), { announce } = useTell(), copy = useCopy();
  const [meaning, setMeaning] = useState<string | null>(null), [busy, setBusy] = useState(false), [problem, setProblem] = useState<Problem | null>(null);
  const form = useRef<HTMLFormElement>(null);
  useKeys(form);
  useEffect(() => {
    if (!arrived) return;
    window.scrollTo({ top: 0 });
    form.current?.focus({ preventScroll: true });
  }, [arrived]);
  useEffect(() => {
    if (meaning !== null) form.current?.querySelector<HTMLElement>("[data-main]")?.focus({ preventScroll: true });
  }, [meaning]);

  const during = async (work: () => Promise<void>) => {
    setBusy(true);
    setProblem(null);
    try {
      await work();
    } catch (e) {
      setProblem(asProblem(e));
      setBusy(false);
    }
  };
  const reveal = () =>
    void during(async () => {
      const { options } = await api.get("/exercises/answer", { query: { exercise_id: card.id } });
      const { hi, en } = card.options[options[0]!]!.text, both = hi === en ? hi : `${hi} · ${en}`;
      setMeaning(both);
      announce({ hi: both, en: both });
      setBusy(false);
    });
  const submit = (e: FormEvent) => {
    e.preventDefault();
    if (meaning === null && !busy) reveal();
  };
  return (
    <form ref={form} tabIndex={-1} data-exercise aria-label={origin} className={css.recall} onSubmit={submit}>
      <div className={css.track} aria-hidden="true"><span style={{ width: `${(100 * place.at) / place.all}%` }} /></div>
      <div className={css.top}>
        <p className={css.origin}>{origin}</p>
        <IconButton icon="copy" label={say({ hi: "कॉपी करें", en: "Copy" })} className={css.copy} onClick={() => void copy(word)} />
      </div>
      <h2 className={css.ask}>{say({ hi: "इस शब्द का क्या अर्थ है?", en: "What does this word mean?" })}</h2>
      <LotusRule small className={css.rule} />
      <p className={css.word}>{meaning === null ? <span lang="sa">{word}</span> : <SanskritWord word={{ text: word, line: word, at: 0 }} />}</p>
      {settings.latin && <p className={css.latin}><Latin>{iast(word)}</Latin></p>}
      {meaning !== null && <p className={css.meaning}>{meaning}</p>}
      <div className={css.foot}>
        {problem && <Notice tone="check"><p>{say(problem.say)}</p></Notice>}
        {meaning === null ? <Button type="submit" kind="main" icon="eye" wide busy={busy}>{say({ hi: "अर्थ देखें", en: "Reveal meaning" })}</Button> : (
          <>
            <p className="small muted">{say({ hi: "“फिर दिखाएँ” चुनने पर यह कल फिर आएगा।", en: "“Show again” brings it back tomorrow." })}</p>
            <div className={css.judge}>
              <Button icon="review" data-pick disabled={busy} onClick={() => void during(() => onJudge(false))}>{say({ hi: "फिर दिखाएँ", en: "Show again" })}</Button>
              <Button kind="main" icon="check" data-pick data-main busy={busy} onClick={() => void during(() => onJudge(true))}>{say({ hi: "याद था", en: "I knew it" })}</Button>
            </div>
          </>
        )}
      </div>
    </form>
  );
}
