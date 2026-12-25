/** Puts a line at the end of a draft. The draft is loaded again right before, so that nothing written elsewhere meanwhile is lost. */
import { useState } from "react";
import { useLocation } from "wouter";
import { asProblem, type Problem } from "@/api/client";
import { changePiece, startPiece } from "@/api/pieces";
import type { Piece } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button } from "@/parts/Button";
import { Choice } from "@/parts/Choice";
import { Dialog } from "@/parts/Dialog";
import { Notice } from "@/parts/Notice";
import { Await } from "@/parts/States";
import { useTell } from "@/parts/Toast";
import { useSay } from "@/text/language";
import css from "./Library.module.css";

const NEW = "new", FEW = 8;
export const withLine = (text: string, line: string): string => (text.trim() ? `${text.replace(/\s+$/, "")}\n${line}` : line);

const append = (id: string, line: string): Promise<Piece> =>
  id === NEW ? startPiece({ kind: "journal", text: line }) : changePiece(id, piece => ({ ...piece, text: withLine(piece.text, line) }));

export function InsertInDraft({ text, onClose }: { text: string; onClose: () => void }) {
  const say = useSay(), { tell } = useTell(), [, go] = useLocation();
  const drafts = useGet("/pieces", { query: { status: "draft", sort: "updated" } });
  const [chosen, setChosen] = useState<string>();
  const [busy, setBusy] = useState(false), [problem, setProblem] = useState<Problem>();
  const to = chosen ?? drafts.data?.[0]?.id ?? NEW;
  const insert = async () => {
    setBusy(true);
    setProblem(undefined);
    try {
      const { id } = await append(to, text);
      tell({ hi: "पंक्ति रचना के अंत में जुड़ गई", en: "The line now stands at the end of the piece" }, { action: { label: { hi: "रचना खोलें", en: "Open the piece" }, run: () => go(`/write/${id}`) } });
      onClose();
    } catch (e) {
      setProblem(asProblem(e));
      setBusy(false);
    }
  };
  return (
    <Dialog title={{ hi: "किस रचना में डालें?", en: "Which piece should get it?" }} onClose={onClose}
      buttons={<><Button onClick={onClose}>{say({ hi: "रहने दें", en: "Cancel" })}</Button><Button kind="main" icon="plus" busy={busy} disabled={!drafts.data} onClick={() => void insert()}>{say({ hi: "डालें", en: "Insert" })}</Button></>}>
      <p lang="sa" className={css.result}>{text}</p>
      <Await of={drafts} small>
        {all => (
          <div className={css.drafts}>
            <Choice look="chips" label={say({ hi: "रचनाएँ", en: "Pieces" })} value={to} onChange={setChosen}
              options={[{ value: NEW, label: say({ hi: "नई रचना", en: "New piece" }) }, ...all.slice(0, FEW).map(p => ({ value: p.id, label: <span className={css.draft}>{p.title || p.start || say({ hi: "बिना शीर्षक", en: "Untitled" })}</span> }))]} />
          </div>
        )}
      </Await>
      {problem && <Notice tone="error" live>{say(problem.say)}</Notice>}
    </Dialog>
  );
}
