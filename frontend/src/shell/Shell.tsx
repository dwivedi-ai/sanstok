/** The frame of every page: the sidebar on a wide screen, the tabs on a phone. The header belongs to `Page`. */
import { useEffect, useRef, type ReactNode } from "react";
import { Link, useLocation } from "wouter";
import peacock from "@/assets/art/peacock.webp";
import { useGet } from "@/api/useGet";
import { Icon } from "@/parts/Icon";
import { LotusRule, Name, Padma } from "@/parts/Ornament";
import { usePhone } from "@/parts/usePhone";
import { count, useSay } from "@/text/language";
import { GROUPS, isIn, REVIEW, tabOf, TABS, type Section } from "./sections";
import css from "./Shell.module.css";

export function Shell({ children }: { children: ReactNode }) {
  const say = useSay(), phone = usePhone();
  const [place] = useLocation();
  const first = useRef(true);
  // A new page starts at its top, and screen readers start reading there.
  useEffect(() => {
    if (first.current) return void (first.current = false);
    // A new draft gets its address while the person is writing in it: that is no new page.
    if (document.activeElement?.closest("#main [contenteditable=true]")) return;
    window.scrollTo(0, 0);
    // A page that put the cursor into one of its fields keeps it there.
    const main = document.getElementById("main"), now = document.activeElement;
    if (!(main?.contains(now) && now?.matches("input, textarea, [contenteditable=true]"))) main?.focus({ preventScroll: true });
  }, [place]);
  const bare = place.startsWith("/start");
  return (
    <div className={`${css.shell} ${bare ? css.bare : ""}`}>
      <a href="#main" className={css.skip} onClick={e => (e.preventDefault(), document.getElementById("main")?.focus())}>{say({ hi: "सीधे मुख्य भाग पर जाएँ", en: "Skip to content" })}</a>
      {!bare && (phone ? <Tabs place={place} /> : <Sidebar place={place} />)}
      <div className={css.page}>{children}</div>
    </div>
  );
}

function useDue(): number {
  return useGet("/home").data?.due ?? 0;
}
function Sidebar({ place }: { place: string }) {
  const say = useSay(), due = useDue();
  const item = (s: Section) => {
    const here = isIn(place, s);
    return (
      <Link key={s.to} href={s.to} className={`${css.item} ${here ? css.active : ""}`} aria-current={here ? "page" : undefined} title={say(s.name)}>
        <Icon name={s.icon} />
        <span className={css.itemName}>{say(s.name)}</span>
        {here ? <Padma size={14} className={css.itemMark} /> : s === REVIEW && due > 0 && <Due n={due} />}
      </Link>
    );
  };
  return (
    <aside className={css.side}>
      <Link href="/" className={css.brand} aria-label="sanstok"><Name /></Link>
      <LotusRule small className={css.brandRule} />
      <nav aria-label={say({ hi: "सभी भाग", en: "All sections" })}>
        {GROUPS.map((group, i) => <div key={i} className={css.group}>{group.map(item)}</div>)}
      </nav>
      <img src={peacock} alt="" className={css.peacock} width={696} height={696} />
    </aside>
  );
}
const Due = ({ n }: { n: number }) => {
  const say = useSay();
  return <span className={css.due}><span aria-hidden="true">{n > 99 ? "99+" : n}</span><span className="sr-only">{say(count(n, { hi: "{n} शब्द बाकी", en: "{n} due" }, { hi: "1 शब्द बाकी", en: "1 due" }))}</span></span>;
};
function Tabs({ place }: { place: string }) {
  const say = useSay(), due = useDue(), now = tabOf(place);
  return (
    <nav className={css.tabs} aria-label={say({ hi: "मुख्य भाग", en: "Main sections" })}>
      {TABS.map(t => (
        <Link key={t.to} href={t.to} className={css.tab} aria-current={t === now ? "page" : undefined}>
          <Icon name={t.icon} />
          <span>{say(t.name)}</span>
          {t === REVIEW && t !== now && due > 0 && <span className={css.dot}><span className="sr-only">{due}</span></span>}
        </Link>
      ))}
    </nav>
  );
}
