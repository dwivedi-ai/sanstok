import river from "@/assets/art/river.webp";
import type { Bi } from "@/api/shapes";
import { ButtonLink } from "@/parts/Button";
import { Row, Rows } from "@/parts/Rows";
import { useSettings } from "@/settings/settings";
import { Page } from "@/shell/Page";
import { SETTINGS } from "@/shell/sections";
import { useSay } from "@/text/language";
import css from "./Settings.module.css";

const KEYS: [Bi, string][] = [
  [{ hi: "शब्द का अर्थ", en: "Open word" }, "Alt + Enter"],
  [{ hi: "जाँचें", en: "Check" }, "Ctrl + Enter"],
  [{ hi: "अगला या पिछला शब्द", en: "Move by word" }, "← →"],
  [{ hi: "वापस लें", en: "Undo" }, "Ctrl + Z"],
  [{ hi: "फिर से करें", en: "Redo" }, "Ctrl + Y"],
  [{ hi: "पैनल बंद करें", en: "Close panel" }, "Esc"],
  [{ hi: "सब चुनें", en: "Select all" }, "Ctrl + A"],
  [{ hi: "चुना पाठ कॉपी करें", en: "Copy selection" }, "Ctrl + C"],
  [{ hi: "पेस्ट करें", en: "Paste" }, "Ctrl + V"],
  [{ hi: "प्रिंट करें", en: "Print" }, "Ctrl + P"],
];
export function Keys() {
  const say = useSay(), { settings, change } = useSettings();
  return (
    <Page title={SETTINGS.name} back="/settings">
      <h1 className={`display ${css.title}`}>{say({ hi: "कीबोर्ड से काम करें", en: "Keyboard shortcuts" })}</h1>
      <div className="columns">
        <section className="card" aria-label={say({ hi: "कीबोर्ड से काम करें", en: "Keyboard shortcuts" })}>
          <dl className={css.keys}>
            {KEYS.map(([name, keys]) => <div key={keys}><dt>{say(name)}</dt><dd lang="en"><kbd>{keys}</kbd></dd></div>)}
          </dl>
          <p className={css.mac}>{say({ hi: "Mac पर Ctrl की जगह ⌘ दबाएँ।", en: "On Mac, use ⌘ in place of Ctrl." })}</p>
          <ButtonLink to="/write" kind="main" icon="write" wide>{say({ hi: "लिखें", en: "Open editor" })}</ButtonLink>
        </section>
        <section className={`card ${css.reading}`}>
          <img src={river} alt="" className={css.river} />
          <h2 className="heading">{say({ hi: "पढ़ने के साधन", en: "Reading tools" })}</h2>
          <Rows lines>
            <Row icon="keyboard" title="IAST" more={settings.latin ? say({ hi: "देवनागरी के नीचे दिख रहा है", en: "Shown below Devanagari" }) : say({ hi: "देवनागरी के नीचे दिखाएँ", en: "Show below Devanagari" })} onClick={() => void change({ latin: !settings.latin })} />
            <Row icon="settings" title={say({ hi: "अक्षर का आकार", en: "Text size" })} more={say({ hi: "आकार बदलें", en: "Change size" })} to="/settings" />
          </Rows>
        </section>
      </div>
    </Page>
  );
}
