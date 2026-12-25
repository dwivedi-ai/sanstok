import type { ReactNode } from "react";
import peacock from "@/assets/art/peacock.webp";
import river from "@/assets/art/river.webp";
import type { Bi } from "@/api/shapes";
import { Icon } from "@/parts/Icon";
import { Page } from "@/shell/Page";
import { useSay } from "@/text/language";
import css from "./Start.module.css";

/** The sheet with a picture beside it that all pages of the first start share. */
export function Frame({ title, text, local = false, children }: { title: Bi; text?: ReactNode; local?: boolean; children: ReactNode }) {
  const say = useSay();
  return (
    <Page title={title} brand>
      <section className={css.sheet}>
        <picture className={css.picture}>
          <source media="(max-width: 899px)" srcSet={river} />
          <img src={peacock} alt="" />
        </picture>
        <div className={css.side}>
          <h1 className={css.title}>{say(title)}</h1>
          {text && <div className={css.text}>{text}</div>}
          {children}
          {local && <p className={css.local}><Icon name="lock" size={18} />{say({ hi: "आपकी रचनाएँ इसी कंप्यूटर पर रहती हैं।", en: "Your writing stays on this computer." })}</p>}
        </div>
      </section>
    </Page>
  );
}
