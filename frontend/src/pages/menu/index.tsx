import { Row, Rows } from "@/parts/Rows";
import { Page } from "@/shell/Page";
import { GROUPS, MENU } from "@/shell/sections";
import { useSettings } from "@/settings/settings";
import { useSay } from "@/text/language";
import river from "@/assets/art/river.webp";
import css from "./Menu.module.css";

/** Every section on one page; on a phone the way to those without a tab. */
export default function Menu() {
  const say = useSay();
  const { settings, change, dark } = useSettings();
  return (
    <Page title={MENU.name}>
      <h1 className={`display ${css.title}`}>{say({ hi: "सभी पृष्ठ", en: "All sections" })}</h1>
      <div className="columns">
        <nav className="card" aria-label={say({ hi: "सभी पृष्ठ", en: "All sections" })}>
          <Rows>{GROUPS.flat().map(s => <Row key={s.to} icon={s.icon} title={say(s.name)} to={s.to} />)}</Rows>
        </nav>
        <section className={`card ${css.side}`}>
          <img src={river} alt="" className={css.river} />
          <h2 className="heading">{say({ hi: "अपनी पसंद", en: "Preferences" })}</h2>
          <Rows lines>
            <Row icon="globe" title={<><span lang="hi">हिन्दी</span> / <span lang="en">English</span></>} more={say({ hi: "भाषा", en: "Language" })} onClick={() => void change({ language: settings.language === "hi" ? "en" : "hi" })} />
            <Row icon="keyboard" title={settings.latin ? <><span lang="hi">देवनागरी</span> + IAST</> : <span lang="hi">देवनागरी</span>} more={say({ hi: "लिपि", en: "Script" })} onClick={() => void change({ latin: !settings.latin })} />
            <Row icon={dark ? "sun" : "moon"} title={say({ hi: "रंग", en: "Appearance" })} more={dark ? say({ hi: "गहरा", en: "Dark" }) : say({ hi: "हल्का", en: "Light" })} onClick={() => void change({ theme: dark ? "light" : "dark" })} />
          </Rows>
        </section>
      </div>
    </Page>
  );
}
