/** The dictionary: searching as one types, looking through it, and the page of one word. The query stands in the address. */
import { useCallback, useEffect, useId, useRef, useState } from "react";
import { Route, useLocation, useSearchParams } from "wouter";
import type { Bi, Entry } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button } from "@/parts/Button";
import { Icon } from "@/parts/Icon";
import { Menu } from "@/parts/Menu";
import { Row, Rows } from "@/parts/Rows";
import { moveAlong } from "@/parts/roving";
import { Search } from "@/parts/Search";
import { SideCard } from "@/parts/SideCard";
import { Loading, State, Trouble } from "@/parts/States";
import { Page } from "@/shell/Page";
import { DICTIONARY } from "@/shell/sections";
import { count, useSay } from "@/text/language";
import { useWord } from "@/word/word";
import { levelName, LEVELS } from "../library/levels";
import { Both } from "../words/Said";
import { BriefLine, Browse, placeOf } from "./Browse";
import css from "./Dictionary.module.css";
import { EntryPage } from "./EntryPage";
import { byRank, formHit } from "./found";
import { HitLine, IsAForm, Nothing } from "./Hits";
import { forgetRecent, useRecent } from "./recent";
import { HINT } from "./SideDictionary";
import { useFound } from "./useFound";

const HOME = "/dictionary";
const FOUND: [Bi, Bi] = [{ hi: "{n} शब्द मिले", en: "{n} words found" }, { hi: "1 शब्द मिला", en: "1 word found" }];
/** The address is written after a short pause; browsers allow only so many changes in a short time. */
const WRITING = 300;

export default function Dictionary() {
  const [asked, ask] = useSearchParams(), [place, go] = useLocation();
  const inAddress = asked.get("q") ?? "", [text, setText] = useState(inAddress);
  const field = useRef<HTMLDivElement>(null), written = useRef(inAddress), hint = useId(), say = useSay();
  const onEntry = place !== HOME;

  // Going back or following a link changes the address from outside; then the field follows it.
  if (written.current !== inAddress && !onEntry) (written.current = inAddress, setText(inAddress));
  const write = useCallback((q: string) => {
    if (written.current === q) return;
    written.current = q;
    ask(old => { const now = new URLSearchParams(old); if (q) now.set("q", q); else now.delete("q"); return now; }, { replace: true });
  }, [ask]);
  useEffect(() => {
    if (onEntry) return;
    const timer = setTimeout(() => write(text.trim()), WRITING);
    return () => clearTimeout(timer);
  }, [text, onEntry, write]);

  /** Typing on the page of a word goes back to the search, with the cursor still in the field. */
  const type = (next: string) => {
    setText(next);
    if (!onEntry) return;
    written.current = next.trim();
    go(next.trim() ? `${HOME}?q=${encodeURIComponent(next.trim())}` : HOME);
    requestAnimationFrame(() => field.current?.querySelector("input")?.focus());
  };
  return (
    <Page title={DICTIONARY.name} back={onEntry ? (inAddress ? `${HOME}?q=${encodeURIComponent(inAddress)}` : HOME) : undefined}>
      {!onEntry && <h1 className={`display ${css.title}`}>{say({ hi: "शब्द खोजें", en: "Find a word" })}</h1>}
      <div ref={field}>
        <Search label={{ hi: "शब्द खोजें", en: "Find a word" }} value={onEntry ? inAddress : text} onType={type} onDown={() => document.querySelector<HTMLElement>(`.${css.lines} a`)?.focus()} hint={onEntry ? undefined : hint} autoFocus={!onEntry} className={onEntry ? css.sa : `${css.sa} ${css.large}`} />
      </div>
      {!onEntry && <p id={hint} className={css.hint}>{say(HINT)}</p>}
      <Route path="/dictionary"><Finding text={text} onText={setText} onLeave={() => write(text.trim())} /></Route>
      <Route path="/dictionary/:id">{({ id }) => <EntryPage key={id} id={id} query={inAddress} />}</Route>
    </Page>
  );
}

type Order = "best" | "common";
const ORDER: Record<Order, Bi> = { best: { hi: "सटीक पहले", en: "Best match" }, common: { hi: "आम शब्द पहले", en: "Common first" } };

function Finding({ text, onText, onLeave }: { text: string; onText: (text: string) => void; onLeave: () => void }) {
  const say = useSay(), { open } = useWord(), [asked, ask] = useSearchParams();
  const { query, found, old, problem, retry } = useFound(text), typed = !!text.trim();
  const level = Number(asked.get("level")) || undefined, order: Order = asked.get("order") === "common" ? "common" : "best";
  const topics = useGet("/dictionary/topics"), topic = topics.data?.find(t => t.id === asked.get("topic"));
  const change = (name: string, value: string | undefined) => ask(before => { const now = new URLSearchParams(before); if (value) now.set(name, value); else now.delete(name); return now; }, { replace: true });

  const inLevel = found?.hits.filter(h => !level || h.entry.level === level) ?? [], hits = order === "common" ? byRank(inLevel) : inLevel;
  const form = found && formHit(found.hits);
  const main = problem ? <Trouble problem={problem} onRetry={retry} /> : !typed ? <Browse level={level} topic={topic} /> : !found ? <section className="card"><Loading /></section>
    : !found.hits.length ? (old ? <section className="card"><Loading /></section> : <Nothing query={query} spelling={found.spelling} onTry={onText} onClear={() => onText("")} onOpen={open} />)
    : (
      <section className="card" aria-busy={old}>
        <p className="sr-only" role="status">{old ? "" : say(count(hits.length, ...FOUND))}</p>
        {form && <div className={css.form}><Icon name="layers" /><IsAForm hit={form} /></div>}
        <ul className={css.lines} onKeyDown={e => moveAlong(e, "a")}>
          {hits.map(hit => <HitLine key={hit.entry.id} hit={hit} query={query} to={placeOf(hit.entry.id, query)} onPick={onLeave} />)}
        </ul>
        {!old && form && hits.length < 3 && <SameRoot of={form.entry} but={hits.map(h => h.entry.id)} />}
        {!hits.length && <State small icon="learn" title={{ hi: "इस स्तर में कोई शब्द नहीं मिला", en: "No words of this level" }}><Button kind="soft" onClick={() => change("level", undefined)}>{say({ hi: "सभी स्तर दिखाएँ", en: "Show all levels" })}</Button></State>}
      </section>
    );
  return (
    <>
      <div className={css.filters}>
        <Menu align="start" label={say({ hi: "स्तर", en: "Level" })} trigger={menu => <Button icon="learn" after="down" {...menu}>{say(level ? levelName(level) : { hi: "स्तर A–E", en: "Level A–E" })}</Button>}
          items={[{ key: "all", label: say({ hi: "सभी स्तर", en: "All levels" }), chosen: !level, run: () => change("level", undefined) }, ...LEVELS.map(l => ({ key: String(l), label: say(levelName(l)), chosen: l === level, run: () => change("level", String(l)) }))]} />
        {typed ? (
          <Menu align="start" label={say({ hi: "क्रम", en: "Order" })} trigger={menu => <Button icon="tools" after="down" {...menu}>{say(ORDER[order])}</Button>}
            items={(["best", "common"] as const).map(o => ({ key: o, label: say(ORDER[o]), chosen: o === order, run: () => change("order", o === "best" ? undefined : o) }))} />
        ) : topics.data && (
          <Menu align="start" label={say({ hi: "विषय", en: "Topic" })} trigger={menu => <Button icon="book" after="down" {...menu}>{topic ? say(topic.title) : say({ hi: "सभी विषय", en: "All topics" })}</Button>}
            items={[{ key: "", label: say({ hi: "सभी विषय", en: "All topics" }), chosen: !topic, run: () => change("topic", undefined) }, ...topics.data.map(t => ({ key: t.id, label: say(t.title), chosen: t === topic, run: () => change("topic", t.id) }))]} />
        )}
      </div>
      <div className={css.room}>
        <div className="columns">
          {main}
          <Recently onText={onText} />
        </div>
      </div>
    </>
  );
}

/** A form leads to few words, so those of the same root stand below: गति beside गच्छति. */
function SameRoot({ of, but }: { of: Entry; but: string[] }) {
  const say = useSay(), ids = (of.related ?? []).filter(id => !but.includes(id)).slice(0, 4);
  const words = useGet(ids.length ? "/words" : null, { query: { id: ids } }).data;
  return words?.length ? (
    <section className={css.sameRoot}>
      <h2 className="heading">{say({ hi: "इसी से जुड़े शब्द", en: "Related words" })}</h2>
      <ul className={css.lines}>{words.map(word => <BriefLine key={word.id} word={word} />)}</ul>
    </section>
  ) : null;
}

/** What was looked up last; before that, what can be typed at all. */
const TRIES = ["गच्छति", "gacchati", "नदी", "पानी", "to go"];
function Recently({ onText }: { onText: (text: string) => void }) {
  const say = useSay(), recent = useRecent();
  if (!recent.length)
    return (
      <SideCard title={say({ hi: "ऐसे भी खोज सकते हैं", en: "Things to try" })} picture>
        <p className="muted">{say({ hi: "शब्द किसी भी रूप में लिखें, या उसका अर्थ:", en: "Type a word in any form, or its meaning:" })}</p>
        <div className={css.tries}>{TRIES.map(t => <Button key={t} kind="soft" onClick={() => onText(t)}><span lang={/^[\x20-\x7e]*$/.test(t) ? "en" : "sa"}>{t}</span></Button>)}</div>
      </SideCard>
    );
  return (
    <SideCard title={say({ hi: "हाल की खोजें", en: "Recent searches" })}>
      <Rows lines>{recent.map(r => <Row key={r.id} icon="review" title={<span lang="sa" className={css.rowWord}>{r.lemma.deva}</span>} more={<Both {...r.meaning} />} to={placeOf(r.id)} />)}</Rows>
      <Button kind="quiet" onClick={forgetRecent}>{say({ hi: "सूची मिटाएँ", en: "Clear the list" })}</Button>
    </SideCard>
  );
}
