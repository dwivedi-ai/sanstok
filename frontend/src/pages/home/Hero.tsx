/** The wide card with the river: one thing to do, and nothing beside it. */
import type { ReactNode } from "react";
import river from "@/assets/art/river.webp";
import { Chip } from "@/parts/Choice";
import css from "./Home.module.css";

export function Hero({ chip, title, text, children }: { chip?: ReactNode; title: string; text?: string; children: ReactNode }) {
  return (
    <section className={css.hero} aria-label={title}>
      <img src={river} alt="" className={css.river} />
      <div className={css.inside}>
        {chip && <Chip>{chip}</Chip>}
        <h2 className={css.title}>{title}</h2>
        {text && <p className={css.text}>{text}</p>}
        <div className={css.button}>{children}</div>
      </div>
    </section>
  );
}
