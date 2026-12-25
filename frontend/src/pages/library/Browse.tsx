/** The library's first page, a page for each collection, and the search over all of it. What is asked for stands in the address. */
import { useMemo, useState } from "react";
import { useSearchParams } from "wouter";
import type { Bi } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button, ButtonLink } from "@/parts/Button";
import { Icon } from "@/parts/Icon";
import { Menu } from "@/parts/Menu";
import { Row, Rows } from "@/parts/Rows";
import { Sanskrit } from "@/parts/Sanskrit";
import { Search } from "@/parts/Search";
import { SideCard } from "@/parts/SideCard";
import { Await, State } from "@/parts/States";
import { Page } from "@/shell/Page";
import { LIBRARY } from "@/shell/sections";
import { count, fill, useSay } from "@/text/language";
import { MISQUOTES, placeOf, SEARCHED, STEPS, TO_READ, TO_WRITE, useEntries, type Collection } from "./collections";
import { isEmpty, isSanskrit, matching, type Entry, type Wish } from "./entries";
import { levelName, LEVELS } from "./levels";
import css from "./Library.module.css";
import { useSaved } from "./saved";

const ALL_LEVELS: Bi = { hi: "सभी स्तर", en: "All levels" };
const ALL_TAGS: Bi = { hi: "सभी विषय", en: "All topics" };
const FOUND: [Bi, Bi] = [{ hi: "{n} मिले", en: "{n} found" }, { hi: "1 मिला", en: "1 found" }];
const NOTHING: Wish = { text: "", level: undefined, tag: undefined };

function useWish() {
  const [asked, ask] = useSearchParams();
  const wish: Wish = { text: asked.get("q") ?? "", level: Number(asked.get("level")) || undefined, tag: asked.get("tag") ?? undefined };
  const change = (what: Partial<Wish>) => {
    const now = { ...wish, ...what };
    ask({ ...(now.text && { q: now.text }), ...(now.level && { level: String(now.level) }), ...(now.tag && { tag: now.tag }) }, { replace: true });
  };
  return { wish, change, asked: asked.size ? `?${asked}` : "" };
}

export function Library() {
  const say = useSay(), { wish, change, asked } = useWish();
  return (
    <Page title={LIBRARY.name}>
      <h1 className={`display ${css.title}`}>{say(LIBRARY.name)}</h1>
      <Filters wish={wish} change={change} label={{ hi: "शब्द या पंक्ति खोजें", en: "Search a word or line" }} levels tags="all" />
      <div className="columns">
        <div className={css.main}>
          {isEmpty(wish) ? (
            <>
              <section className="card"><Collections of={TO_READ} /></section>
              <section className="card">
                <h2 className="heading">{say({ hi: "लिखते समय काम आने वाला", en: "While you write" })}</h2>
                <Collections of={TO_WRITE} />
              </section>
            </>
          ) : <Everywhere wish={wish} asked={asked} onClear={() => change(NOTHING)} />}
        </div>
        <Saved />
      </div>
    </Page>
  );
}
function Collections({ of }: { of: readonly Collection[] }) {
  return <Rows lines>{of.map(c => <CollectionRow key={c.key} of={c} />)}</Rows>;
}
function CollectionRow({ of }: { of: Collection }) {
  const say = useSay();
  return <Row icon={of.icon} tone={of === MISQUOTES ? "check" : "accent"} title={say(of.name)} more={say(of.about)} to={`/library/${of.key}`} />;
}

interface FiltersProps {
  wish: Wish;
  change: (what: Partial<Wish>) => void;
  label: Bi;
  levels: boolean;
  /** Only the tags that something here has. */
  tags: "all" | ReadonlySet<string>;
}
function Filters({ wish, change, label, levels, tags }: FiltersProps) {
  const say = useSay(), known = useGet("/library/tags").data ?? [];
  const offered = tags === "all" ? known : known.filter(t => tags.has(t.id));
  const tag = offered.find(t => t.id === wish.tag);
  return (
    <div className={css.filters}>
      <div className={css.field}><Search label={label} value={wish.text} onType={text => change({ text })} /></div>
      {levels && (
        <Menu label={say({ hi: "स्तर", en: "Level" })} trigger={open => <Button className={css.filter} icon="tools" after="down" {...open}>{say(wish.level ? levelName(wish.level) : ALL_LEVELS)}</Button>}
          items={[{ key: "all", label: say(ALL_LEVELS), chosen: !wish.level, run: () => change({ level: undefined }) }, ...LEVELS.map(l => ({ key: String(l), label: say(levelName(l)), chosen: wish.level === l, run: () => change({ level: l }) }))]} />
      )}
      {offered.length > 0 && (
        <Menu label={say({ hi: "विषय", en: "Topic" })} trigger={open => <Button className={css.filter} icon="layers" after="down" {...open}>{say(tag?.title ?? ALL_TAGS)}</Button>}
          items={[{ key: "all", label: say(ALL_TAGS), chosen: !wish.tag, run: () => change({ tag: undefined }) }, ...offered.map(t => ({ key: t.id, label: say(t.title), chosen: wish.tag === t.id, run: () => change({ tag: t.id }) }))]} />
      )}
    </div>
  );
}

const FEW = 5;
/** What is found in every collection, a few of each. */
function Everywhere({ wish, asked, onClear }: { wish: Wish; asked: string; onClear: () => void }) {
  const say = useSay();
  // SEARCHED never changes, so the hooks run in the same order every time.
  const all = SEARCHED.map(c => ({ c, loaded: useEntries(c) }));
  const missing = all.find(a => a.loaded.data === undefined);
  if (missing) return <Await of={missing.loaded}>{() => null}</Await>;
  const found = all.map(({ c, loaded }) => ({ c, entries: matching(loaded.data!, wish) })).filter(f => f.entries.length);
  const total = found.reduce((n, f) => n + f.entries.length, 0);
  return (
    <>
      <p className="small muted" role="status">{say(count(total, ...FOUND))}</p>
      {!total && <Nothing onClear={onClear} />}
      {found.map(({ c, entries }) => (
        <section key={c.key} className="card" aria-labelledby={`found-${c.key}`}>
          <h2 id={`found-${c.key}`} className={`heading ${css.found}`}>{say(c.name)} <span className="small muted">{entries.length}</span></h2>
          <Entries of={c} entries={entries.slice(0, FEW)} />
          {entries.length > FEW && <ButtonLink to={`/library/${c.key}${asked}`} kind="soft" after="next" wide className={css.more}>{say(fill({ hi: "सभी {n} देखें", en: "See all {n}" }, { n: entries.length }))}</ButtonLink>}
        </section>
      ))}
    </>
  );
}

const PORTION = 40;
export function CollectionPage({ of }: { of: Collection }) {
  const say = useSay(), { wish, change } = useWish(), loaded = useEntries(of);
  const tags = useMemo(() => new Set(loaded.data?.flatMap(e => e.tags)), [loaded.data]);
  const [shown, setShown] = useState(PORTION);
  return (
    <Page title={LIBRARY.name} back="/library">
      <h1 className="display">{say(of.name)}</h1>
      <p className={`muted ${css.lead}`}>{say(of.about)}</p>
      <Filters wish={wish} change={change} label={{ hi: "यहाँ खोजें", en: "Search here" }} levels={!!loaded.data?.some(e => e.level)} tags={tags} />
      <div className="columns">
        <div className={css.main}>
          <Await of={loaded}>
            {entries => {
              const found = matching(entries, wish);
              if (!found.length) return <Nothing onClear={() => change(NOTHING)} />;
              return (
                <>
                  <p className="small muted" role="status">{say(count(found.length, ...FOUND))}</p>
                  <section className="card" aria-label={say(of.name)}>
                    <Entries of={of} entries={found.slice(0, shown)} />
                    {found.length > shown && <Button kind="soft" after="down" wide className={css.more} onClick={() => setShown(shown + PORTION)}>{say({ hi: "और दिखाएँ", en: "Show more" })}</Button>}
                  </section>
                </>
              );
            }}
          </Await>
        </div>
        <Explore besides={of} />
      </div>
    </Page>
  );
}
function Nothing({ onClear }: { onClear: () => void }) {
  const say = useSay();
  return (
    <State icon="search" title={{ hi: "कुछ नहीं मिला", en: "No matches" }} text={{ hi: "दूसरा शब्द, स्तर या विषय लेकर देखें।", en: "Try another word, level or topic." }}>
      <Button kind="main" onClick={onClear}>{say({ hi: "खोज मिटाएँ", en: "Clear search" })}</Button>
    </State>
  );
}
function Entries({ of, entries }: { of: Collection; entries: readonly Entry[] }) {
  const say = useSay();
  return (
    <Rows lines>
      {entries.map(e => (
        <Row key={e.id} icon={e.doubtful ? "warn" : of.icon} tone={e.doubtful ? "check" : "accent"} to={of === STEPS ? undefined : placeOf(of, e.id)}
          title={isSanskrit(e.name) ? <Sanskrit of={e.name} size="form" /> : say(e.name)}
          more={<span className={of === STEPS ? undefined : css.short}>{e.level && `${say(levelName(e.level))} · `}{say(e.more)}</span>} />
      ))}
    </Rows>
  );
}

/** The way to the other collections, beside everything that is opened. */
export function Explore({ besides }: { besides?: Collection }) {
  const say = useSay();
  return (
    <SideCard title={say({ hi: "पुस्तकालय में और", en: "Explore the library" })}>
      <Rows lines>{TO_READ.filter(c => c !== besides).map(c => <CollectionRow key={c.key} of={c} />)}</Rows>
    </SideCard>
  );
}
function Saved() {
  const say = useSay(), { lines } = useSaved();
  return (
    <SideCard title={say({ hi: "सहेजे हुए", en: "Saved for later" })} picture>
      {lines.length ? (
        <>
          <Rows lines>{lines.map(l => <Row key={l.place} icon="save" title={isSanskrit(l.name) ? <Sanskrit of={l.name} size="table" /> : say(l.name)} more={say(l.about)} to={l.place} />)}</Rows>
          <p className={`small muted ${css.kept}`}><Icon name="lock" size={18} />{say({ hi: "ये केवल इसी ब्राउज़र में सहेजे हैं।", en: "These are kept in this browser only." })}</p>
        </>
      ) : <p className="muted">{say({ hi: "किसी अंश या पंक्ति पर “सहेजें” दबाएँ, वह यहाँ मिलेगी।", en: "Press “Save” on a passage or a line and you will find it here." })}</p>}
    </SideCard>
  );
}
