/** The forms of a word as tiles. The first four, or all in their groups. */
import type { Entry, Transformation } from "@/api/shapes";
import { Icon } from "@/parts/Icon";
import { Sanskrit } from "@/parts/Sanskrit";
import { useSay } from "@/text/language";
import { GROUPS, mainTiles, tileTitle } from "./forms";
import css from "./Tiles.module.css";

interface TilesProps {
  all: readonly Transformation[];
  entry: Pick<Entry, "verb">;
  /** Shows every form in its group instead of the first four. */
  open: boolean;
  /** The id of the tile that the chosen form belongs to. */
  now?: string;
  onPick: (tile: Transformation) => void;
}
export function Tiles({ all, entry, open, now, onPick }: TilesProps) {
  const say = useSay();
  const tile = (t: Transformation) => (
    <button key={t.id} type="button" className={css.tile} aria-current={t.id === now || undefined} onClick={() => onPick(t)}>
      <span className={css.title}>{say(tileTitle(t))}</span>
      <Sanskrit of={t.sample.text} size="form" className={css.form} />
      <Icon name="next" size={17} className={css.arrow} />
    </button>
  );
  if (!open) return <div className={css.tiles}>{mainTiles(all, entry).map(tile)}</div>;
  const groups = [...new Set(all.map(t => t.group))];
  return groups.map(group => (
    <section key={group} className={css.group}>
      <h4 className={css.groupTitle}>{say(GROUPS[group])}</h4>
      <div className={css.tiles}>{all.filter(t => t.group === group).map(tile)}</div>
    </section>
  ));
}
