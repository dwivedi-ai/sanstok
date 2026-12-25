/** A page: its header with the name, the switch for IAST, the language and the colours, and its content below. */
import { useEffect, type ReactNode } from "react";
import { Link, useLocation } from "wouter";
import type { Bi } from "@/api/shapes";
import { IconButton } from "@/parts/Button";
import { Toggle } from "@/parts/Choice";
import { Icon } from "@/parts/Icon";
import { Menu } from "@/parts/Menu";
import { Name, Surya } from "@/parts/Ornament";
import { usePhone } from "@/parts/usePhone";
import { useSettings } from "@/settings/settings";
import { useSay, type Language } from "@/text/language";
import css from "./Page.module.css";
import { useProgram } from "./program";

interface PageProps {
  title: Bi;
  /** Beside the title, such as "Saved locally". */
  status?: ReactNode;
  /** Shows the name of the program in place of the title, for the pages without the sidebar. */
  brand?: boolean;
  /** Shows an arrow back to this place beside the title. */
  back?: string;
  /** Fills the height of the window and scrolls inside, as the writing desk does. */
  full?: boolean;
  children: ReactNode;
}
const BACK: Bi = { hi: "वापस", en: "Back" };

export function Page({ title, status, back, brand = false, full = false, children }: PageProps) {
  const say = useSay(), phone = usePhone(), name = say(title);
  const { there } = useProgram();
  const [, go] = useLocation();
  useEffect(() => void (document.title = `${name} · sanstok`), [name]);
  return (
    <>
      <header className={css.head}>
        <div className={css.bar}>
          {brand ? <Link href="/" className={css.brand} aria-label="sanstok"><Name /></Link> : back ? <IconButton icon="back" label={say(BACK)} size={20} className={css.onHead} onClick={() => go(back)} /> : phone && <Link href="/menu" className={css.menu} aria-label={say({ hi: "मेनू", en: "Menu" })}><Icon name="menu" /></Link>}
          {!brand && <p className={css.title}>{name}</p>}
          {status && <div className={css.status}>{status}</div>}
          {!phone && <Surya className={css.surya} />}
          <Tools />
        </div>
      </header>
      {!there && <p className={css.offline} role="status"><Icon name="warn" size={20} />{say({ hi: "प्रोग्राम जवाब नहीं दे रहा। आपका लिखा यहीं रहेगा; वह लौटते ही काम आगे चलेगा।", en: "The program is not answering. Your text stays here; work goes on as soon as it is back." })}</p>}
      <main id="main" tabIndex={-1} aria-label={name} className={`${css.main} ${full ? css.full : ""}`}>{children}</main>
    </>
  );
}

const LANGUAGES: Record<Language, string> = { hi: "हिन्दी", en: "English" };
function Tools() {
  const say = useSay(), phone = usePhone();
  const { settings, change, dark } = useSettings();
  return (
    <div className={css.tools}>
      <Toggle on={settings.latin} onChange={latin => void change({ latin })} className={css.latin}><span lang="en">IAST</span></Toggle>
      <span className={css.line} />
      <Menu
        label={say({ hi: "भाषा", en: "Language" })}
        items={(["hi", "en"] as const).map(l => ({ key: l, label: LANGUAGES[l], lang: l, chosen: settings.language === l, run: () => void change({ language: l }) }))}
        trigger={open => (
          <button type="button" className={css.language} {...open}>
            <Icon name="globe" size={19} /><span>{LANGUAGES[settings.language]}</span><Icon name="down" size={18} />
          </button>
        )}
      />
      {!phone && <IconButton icon={dark ? "sun" : "moon"} label={dark ? say({ hi: "उजला रंग", en: "Light mode" }) : say({ hi: "गहरा रंग", en: "Dark mode" })} onClick={() => void change({ theme: dark ? "light" : "dark" })} />}
    </div>
  );
}
