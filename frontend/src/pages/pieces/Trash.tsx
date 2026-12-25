import { useState } from "react";
import { useLocation } from "wouter";
import { api, asProblem, type Problem } from "@/api/client";
import { changed } from "@/api/pieces";
import type { PieceCard } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button, ButtonLink } from "@/parts/Button";
import { Notice } from "@/parts/Notice";
import { Row, Rows } from "@/parts/Rows";
import { Line } from "@/parts/Sanskrit";
import { Await, State } from "@/parts/States";
import { useTell } from "@/parts/Toast";
import { Page } from "@/shell/Page";
import { PIECES } from "@/shell/sections";
import { useSay } from "@/text/language";
import { Start, Tabs } from "./List";
import { kindName, placeOf, Title, useWhen, wordCount } from "./named";
import css from "./Pieces.module.css";

export function Trash() {
  const say = useSay(), trash = useGet("/trash");
  return (
    <Page title={PIECES.name} back="/pieces">
      <h1 className={`display ${css.title}`}>{say({ hi: "कूड़ेदान", en: "Trash" })}</h1>
      <div className="columns">
        <div className={css.list}>
          <Tabs now="trash" />
          <Await of={trash}>
            {list => (list.length ? <Deleted list={list} /> : (
              <State icon="trash" title={{ hi: "कूड़ेदान खाली है", en: "The trash is empty" }} text={{ hi: "हटाई गई रचनाएँ यहाँ आती हैं और वापस लाई जा सकती हैं।", en: "Pieces you delete come here, and can be brought back." }}>
                <ButtonLink to="/pieces" kind="main">{say({ hi: "मेरी रचनाएँ देखें", en: "Back to my writing" })}</ButtonLink>
              </State>
            ))}
          </Await>
        </div>
        <Start />
      </div>
    </Page>
  );
}
function Deleted({ list }: { list: PieceCard[] }) {
  const say = useSay(), when = useWhen(), { tell } = useTell(), [, go] = useLocation();
  const [picked, setPicked] = useState<string>();
  const [busy, setBusy] = useState(false), [problem, setProblem] = useState<Problem>();
  const chosen = list.find(p => p.id === picked) ?? list[0]!;
  const restore = async () => {
    setBusy(true);
    setProblem(undefined);
    try {
      const piece = changed(await api.post("/trash/{piece_id}/restore", { path: { piece_id: chosen.id } }));
      tell({ hi: "रचना वापस आ गई", en: "The piece is back" }, { action: { label: { hi: "रचना देखें", en: "Show the piece" }, run: () => go(placeOf(piece.id)) } });
    } catch (e) {
      setProblem(asProblem(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <section className={`card ${css.sheet}`}>
      <div>
        <h2 className="heading">{say({ hi: "हटाई गई रचनाएँ", en: "Deleted pieces" })}</h2>
        <p className="muted">{say({ hi: "वापस लाने पर रचना अपने सभी संस्करणों के साथ सूची में लौटेगी। यह प्रोग्राम कूड़ेदान को कभी खाली नहीं करता।", en: "Restored pieces return to My writing with all their versions. The program never empties the trash." })}</p>
      </div>
      <Rows lines>
        {list.map(p => <Row key={p.id} icon="document" title={<Title of={p} />} more={[say(kindName(p.kind)), say(wordCount(p.words)), when(p.updated)].join(" · ")} chosen={p.id === chosen.id} onClick={() => setPicked(p.id)} />)}
      </Rows>
      {chosen.start && <div className={css.excerpt}><Line of={chosen.start} size="form" /></div>}
      {problem && <Notice tone="error" live><p>{say(problem.say)}</p></Notice>}
      <Button kind="main" after="review" wide busy={busy} onClick={() => void restore()}>{say({ hi: "वापस लाएँ", en: "Restore selected" })}</Button>
    </section>
  );
}
