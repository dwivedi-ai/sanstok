/** A new piece: the kind, the questions that help one begin, and on to the writing desk. */
import { useState } from "react";
import { useLocation, useSearchParams } from "wouter";
import { asProblem, type Problem } from "@/api/client";
import { startPiece } from "@/api/pieces";
import type { Bi, Template } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button } from "@/parts/Button";
import { Choice } from "@/parts/Choice";
import { Icon } from "@/parts/Icon";
import { Notice } from "@/parts/Notice";
import { Row, Rows } from "@/parts/Rows";
import { Line } from "@/parts/Sanskrit";
import { SideCard } from "@/parts/SideCard";
import { Await } from "@/parts/States";
import { Origin } from "@/pages/library/Detail";
import { isKind, KINDS } from "@/pages/write/kinds";
import { Page } from "@/shell/Page";
import { PIECES } from "@/shell/sections";
import { fill, useSay } from "@/text/language";
import css from "./Pieces.module.css";

const ORDER = ["journal", "letter", "story", "essay", "speech", "memoir", "teaching", "verse"] as const;
type Kind = (typeof ORDER)[number];
const START: Record<Kind, Bi> = {
  journal: { hi: "डायरी लिखें", en: "Start a journal page" },
  letter: { hi: "पत्र लिखें", en: "Start a letter" },
  story: { hi: "कहानी लिखें", en: "Start a story" },
  essay: { hi: "निबंध लिखें", en: "Start an essay" },
  speech: { hi: "भाषण लिखें", en: "Start a speech" },
  memoir: { hi: "संस्मरण लिखें", en: "Start a memoir" },
  teaching: { hi: "सिखाने वाला पाठ लिखें", en: "Start a teaching text" },
  verse: { hi: "पद्य लिखें", en: "Start a verse" },
};

export function New() {
  const say = useSay(), [, go] = useLocation(), [asked, ask] = useSearchParams();
  const templates = useGet("/templates"), wanted = asked.get("kind"), kind: Kind = isKind(wanted) ? wanted : "journal";
  const [busy, setBusy] = useState(false), [problem, setProblem] = useState<Problem>(), template = templates.data?.find(t => t.kind === kind);
  const choose = (next: Kind) => ask({ kind: next }, { replace: true });
  const start = async () => {
    setBusy(true);
    setProblem(undefined);
    try {
      go(`/write/${(await startPiece({ kind })).id}`);
    } catch (e) {
      setProblem(asProblem(e));
      setBusy(false);
    }
  };
  return (
    <Page title={PIECES.name} back="/pieces">
      <h1 className={`display ${css.title}`}>{say({ hi: "नमूना चुनें", en: "Choose a template" })}</h1>
      <div className="columns">
        <section className={`card ${css.sheet}`}>
          <h2 className="heading">{say({ hi: "आप क्या लिखना चाहते हैं?", en: "What will you write?" })}</h2>
          <div className={css.kinds}>
            <Choice look="chips" label={say({ hi: "विधा", en: "Genre" })} value={kind} onChange={choose}
              options={ORDER.map(k => ({ value: k, label: <span className={css.option}>{k === kind && <Icon name="check" size={18} />}{say(KINDS[k])}</span> }))} />
          </div>
          <Await of={templates}>{() => template && <Questions of={template} name={KINDS[kind]} />}</Await>
          {problem && <Notice tone="error" live><p>{say(problem.say)}</p></Notice>}
          <Button kind="main" after="write" wide busy={busy} onClick={() => void start()}>{say(START[kind])}</Button>
          {template && <OldWriters key={kind} of={template} />}
        </section>
        <Recent templates={templates.data} onChoose={choose} />
      </div>
    </Page>
  );
}
function Questions({ of: template, name }: { of: Template; name: Bi }) {
  const say = useSay();
  return (
    <>
      <p className="muted">{say(template.what)}</p>
      <section className={css.prompts}>
        <h3 className={css.promptsTitle}>{say(fill({ hi: "{kind}: लिखने से पहले सोचें", en: "{kind} prompts" }, { kind: say(name) }))}</h3>
        <ol className={css.parts}>
          {template.parts.map(p => (
            <li key={p.id}>
              <p className={css.part}>{say(p.title)}{p.optional && <span className="small muted"> · {say({ hi: "चाहें तो", en: "if you like" })}</span>}</p>
              {p.questions.map((q, i) => <p key={i}>{say(q)}</p>)}
            </li>
          ))}
        </ol>
      </section>
    </>
  );
}
function OldWriters({ of: { tips, formulas } }: { of: Template }) {
  const say = useSay();
  if (!tips.length && !formulas.length) return null;
  return (
    <details className={css.more}>
      <summary>{say({ hi: "पुराने लेखकों से सीखें", en: "Learn from the old writers" })}<Icon name="down" size={18} /></summary>
      <ul className={css.tips}>{tips.map((t, i) => <li key={i}>{say(t)}</li>)}</ul>
      {formulas.map((f, i) => (
        <div key={i}>
          <Line of={f.text} size="form" />
          <p>{say(f.meaning)}</p>
          {f.note && <p className="small muted">{say(f.note)}</p>}
          <Origin sources={[f.source]} />
        </div>
      ))}
    </details>
  );
}
const RECENT = 3;
function Recent({ templates, onChoose }: { templates?: Template[]; onChoose: (kind: Kind) => void }) {
  const say = useSay(), pieces = useGet("/pieces", { query: { sort: "created" } }).data ?? [];
  const kinds = [...new Set(pieces.map(p => p.kind))].filter(isKind).slice(0, RECENT);
  if (!kinds.length) return null;
  return (
    <SideCard picture title={say({ hi: "हाल में इस्तेमाल किए", en: "Recently used" })}>
      <Rows lines>
        {kinds.map(k => {
          const first = templates?.find(t => t.kind === k)?.parts[0]?.questions[0];
          return <Row key={k} icon="document" title={say(KINDS[k])} more={first && say(first)} onClick={() => onChoose(k)} />;
        })}
      </Rows>
    </SideCard>
  );
}
