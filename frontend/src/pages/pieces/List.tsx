/** All pieces, with search, order and kinds. What is asked for stands in the address, so going back finds it again. */
import { useEffect, useRef } from "react";
import { useLocation, useSearchParams } from "wouter";
import type { Bi, PieceCard } from "@/api/shapes";
import { useGet, type Loaded } from "@/api/useGet";
import { Button, ButtonLink } from "@/parts/Button";
import { Choice } from "@/parts/Choice";
import { Menu } from "@/parts/Menu";
import { Row, Rows } from "@/parts/Rows";
import { Search } from "@/parts/Search";
import { SideCard } from "@/parts/SideCard";
import { Await, State } from "@/parts/States";
import { useTell } from "@/parts/Toast";
import { isKind, KINDS } from "@/pages/write/kinds";
import { Page } from "@/shell/Page";
import { PIECES } from "@/shell/sections";
import { count, fill, useSay } from "@/text/language";
import { kindName, placeOf, Title, useWhen, wordCount } from "./named";
import css from "./Pieces.module.css";

type Sort = "updated" | "created" | "title";
const SORTS: Record<Sort, Bi> = { updated: { hi: "हाल में बदली पहले", en: "Last changed" }, created: { hi: "नई पहले", en: "Newest" }, title: { hi: "शीर्षक से", en: "By title" } };
const LATEST = { query: { sort: "updated" } } as const;
const isSort = (x: string | null): x is Sort => x !== null && x in SORTS;

export const TABS = [
  { value: "all", label: { hi: "सभी", en: "All" } },
  { value: "draft", label: { hi: "मसौदे", en: "Drafts" } },
  { value: "finished", label: { hi: "पूरी", en: "Finished" } },
  { value: "trash", label: { hi: "कूड़ेदान", en: "Trash" } },
] as const;
type Tab = (typeof TABS)[number]["value"];

export function Tabs({ now }: { now: Tab }) {
  const say = useSay(), [, go] = useLocation();
  return <Choice label={say({ hi: "कौन-सी रचनाएँ", en: "Which pieces" })} value={now} options={TABS.map(t => ({ ...t, label: say(t.label) }))}
    onChange={tab => go(tab === "trash" ? "/pieces/trash" : tab === "all" ? "/pieces" : `/pieces?show=${tab}`)} />;
}
/** While the next answer is on its way the last one stays on the screen. */
function useLast<T>(loaded: Loaded<T>): Loaded<T> {
  const last = useRef(loaded.data);
  if (loaded.data !== undefined) last.current = loaded.data;
  return loaded.problem ? loaded : { ...loaded, data: last.current };
}

export function List() {
  const say = useSay(), { announce } = useTell(), [asked, ask] = useSearchParams();
  const show = asked.get("show"), kind = asked.get("kind"), q = asked.get("q") ?? "", by = asked.get("sort"), sort = isSort(by) ? by : "updated";
  const status = show === "draft" || show === "finished" ? show : undefined;
  const pieces = useLast(useGet("/pieces", { query: { q: q.trim(), status, kind: isKind(kind) ? kind : undefined, sort } }));
  const all = useGet("/pieces", LATEST).data;
  const change = (what: Record<string, string>) => ask(Object.fromEntries(Object.entries({ ...Object.fromEntries(asked), ...what }).filter(([, v]) => v)), { replace: true });
  const found = pieces.data?.length;
  useEffect(() => {
    if (q && found !== undefined) announce(count(found, { hi: "{n} रचनाएँ मिलीं", en: "{n} pieces found" }, { hi: "1 रचना मिली", en: "1 piece found" }));
  }, [q, found, announce]);
  if (all && !all.length && !q && !status) return <Empty />;
  return (
    <Page title={PIECES.name}>
      <div className={css.titleLine}>
        <h1 className="display">{say(PIECES.name)}</h1>
        <ButtonLink to="/pieces/new" kind="main" icon="plus">{say({ hi: "नई रचना", en: "New piece" })}</ButtonLink>
      </div>
      <div className="columns">
        <div className={css.list}>
          <div className={css.searchLine}>
            <Search label={{ hi: "रचनाएँ खोजें", en: "Search pieces" }} value={q} onType={text => change({ q: text })} />
            <Menu label={say({ hi: "क्रम", en: "Sort" })} trigger={open => <Button className={css.sort} icon="tools" after="down" {...open}>{say({ hi: "क्रम", en: "Sort" })}</Button>}
              items={(Object.keys(SORTS) as Sort[]).map(s => ({ key: s, label: say(SORTS[s]), chosen: s === sort, run: () => change({ sort: s === "updated" ? "" : s }) }))} />
          </div>
          <Tabs now={status ?? "all"} />
          <section className={`card ${css.pieces}`} aria-label={say(PIECES.name)}>
            <Await of={pieces}>
              {list => (list.length ? <Rows lines>{list.map(p => <PieceRow key={p.id} piece={p} />)}</Rows> : (
                <State small icon="search" title={{ hi: "कोई रचना नहीं मिली", en: "No matches" }} text={{ hi: "खोज या विधा बदलकर देखें।", en: "Try another search or genre." }}>
                  <Button kind="soft" onClick={() => ask({}, { replace: true })}>{say({ hi: "सभी रचनाएँ दिखाएँ", en: "Show all pieces" })}</Button>
                </State>
              ))}
            </Await>
            <div className={css.genres}>
              <Menu up align="start" label={say({ hi: "विधा", en: "Genre" })} trigger={open => <Button icon="layers" after="down" {...open}>{say(isKind(kind) ? KINDS[kind] : { hi: "सभी विधाएँ", en: "All genres" })}</Button>}
                items={[{ key: "all", label: say({ hi: "सभी विधाएँ", en: "All genres" }), chosen: !isKind(kind), run: () => change({ kind: "" }) }, ...Object.entries(KINDS).map(([k, name]) => ({ key: k, label: say(name), chosen: k === kind, run: () => change({ kind: k }) }))]} />
            </div>
          </section>
        </div>
        <Start />
      </div>
    </Page>
  );
}
function PieceRow({ piece: p }: { piece: PieceCard }) {
  const say = useSay(), when = useWhen(), done = p.status === "finished";
  return <Row icon={done ? "save" : "document"} tone={done ? "good" : "accent"} title={<Title of={p} />} to={placeOf(p.id)}
    more={[say(kindName(p.kind)), say(done ? { hi: "पूरी", en: "Finished" } : { hi: "मसौदा", en: "Draft" }), say(wordCount(p.words)), when(p.updated)].join(" · ")} />;
}
export function Start() {
  const say = useSay(), latest = useGet("/pieces", LATEST).data?.[0];
  return (
    <SideCard picture title={say({ hi: "लिखना शुरू करें", en: "Start writing" })}>
      <Rows lines>
        <Row icon="layers" title={say({ hi: "नमूना चुनें", en: "Choose a template" })} more={say(fill({ hi: "{n} विधाएँ", en: "{n} genres" }, { n: Object.keys(KINDS).length }))} to="/pieces/new" />
        {latest && <Row icon="review" title={say({ hi: "पुराने संस्करण", en: "Earlier versions" })} more={<Title of={latest} size="table" />} to={placeOf(latest.id, "/versions")} />}
        {latest && <Row icon="download" title={say({ hi: "पूरा करके सहेजें", en: "Finish and preserve" })} more={<Title of={latest} size="table" />} to={placeOf(latest.id, "/preserve")} />}
      </Rows>
    </SideCard>
  );
}
function Empty() {
  const say = useSay(), trash = useGet("/trash").data;
  return (
    <Page title={PIECES.name}>
      <State icon="write" title={{ hi: "अपनी पहली रचना शुरू करें", en: "Start your first piece" }} text={{ hi: "कोई नमूना चुनें, कुछ सवाल आपको शुरू करा देंगे।", en: "Pick a template to start with a few questions." }}>
        <ButtonLink to="/pieces/new" kind="main" icon="layers">{say({ hi: "नमूना चुनें", en: "Choose a template" })}</ButtonLink>
        {!!trash?.length && <ButtonLink to="/pieces/trash" icon="trash">{say({ hi: "कूड़ेदान देखें", en: "Look in the trash" })}</ButtonLink>}
      </State>
    </Page>
  );
}
