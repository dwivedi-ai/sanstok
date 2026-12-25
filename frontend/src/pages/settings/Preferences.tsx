import { useId, type ReactNode } from "react";
import type { Bi, Settings, SettingsChange } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Choice, type Option } from "@/parts/Choice";
import { useCopy } from "@/parts/Copy";
import { Field } from "@/parts/Field";
import { Icon } from "@/parts/Icon";
import { Row, Rows } from "@/parts/Rows";
import { Sanskrit } from "@/parts/Sanskrit";
import { useTell } from "@/parts/Toast";
import { useSettings } from "@/settings/settings";
import { Page } from "@/shell/Page";
import { SETTINGS } from "@/shell/sections";
import { useSay } from "@/text/language";
import css from "./Settings.module.css";

const SIZES = { small: 90, medium: 100, large: 120 } as const;
type Size = keyof typeof SIZES;
const sizeOf = (percent: number): Size | null => (Object.keys(SIZES) as Size[]).find(s => SIZES[s] === percent) ?? null;
type Joining = NonNullable<Settings["style"]> | "lessons";

export function Preferences() {
  const say = useSay(), { settings, change } = useSettings(), { tell } = useTell();
  const page = useGet("/settings").data;
  const copy = useCopy();
  const set = async (what: SettingsChange) => {
    const problem = await change(what);
    if (problem) tell({ hi: "यह सहेजा नहीं गया", en: "That was not saved" }, { bad: true, more: problem.say });
  };
  const options = <const T extends string>(...list: [T, string, string][]): Option<T>[] => list.map(([value, hi, en]) => ({ value, label: say({ hi, en }) }));
  return (
    <Page title={SETTINGS.name}>
      <h1 className={`display ${css.title}`}>{say({ hi: "अपनी पसंद", en: "Preferences" })}</h1>
      <div className="columns">
        <div className="stack">
          <section className={`card ${css.form}`} aria-label={say({ hi: "अपनी पसंद", en: "Preferences" })}>
            <Setting name={{ hi: "भाषा", en: "Language" }}>{label => <Choice label={label} value={settings.language} options={[{ value: "hi", label: "हिन्दी", lang: "hi" }, { value: "en", label: "English", lang: "en" }]} onChange={language => void set({ language })} />}</Setting>
            <Setting name={{ hi: "लिपि", en: "Script" }}>{label => <Choice label={label} value={settings.latin ? "both" : "deva"} options={[{ value: "deva", label: "देवनागरी", lang: "hi" }, { value: "both", label: "देवनागरी + IAST", lang: "hi" }]} onChange={v => void set({ latin: v === "both" })} />}</Setting>
            <Setting name={{ hi: "अक्षर का आकार", en: "Text size" }}>{label => <Choice label={label} value={sizeOf(settings.text_size)} options={options(["small", "छोटा", "Small"], ["medium", "मध्यम", "Medium"], ["large", "बड़ा", "Large"])} onChange={v => void set({ text_size: SIZES[v] })} />}</Setting>
            <Setting name={{ hi: "रंग", en: "Appearance" }}>{label => <Choice label={label} value={settings.theme} options={options(["light", "हल्का", "Light"], ["dark", "गहरा", "Dark"], ["system", "सिस्टम", "System"])} onChange={theme => void set({ theme })} />}</Setting>
            <Setting name={{ hi: "उत्तर से पहले संकेत", en: "Hints before the answer" }}>{label => <Choice label={label} value={settings.hint_speed} options={options(["quick", "एक", "One"], ["normal", "दो", "Two"], ["slow", "तीन", "Three"])} onChange={hint_speed => void set({ hint_speed })} />}</Setting>
            <Setting name={{ hi: "रचनाओं का फ़ोल्डर", en: "Writing folder" }}>
              {label => (
                <button type="button" className={css.folder} aria-label={`${label}: ${page?.folder ?? ""}. ${say({ hi: "पता कॉपी करें", en: "Copy the path" })}`} disabled={!page} onClick={() => page && void copy(page.folder, { hi: "फ़ोल्डर का पता कॉपी हो गया", en: "The path of the folder is copied" })}>
                  <Icon name="folder" />
                  <span className={css.path} translate="no">{page?.folder ?? "…"}</span>
                  <Icon name="copy" size={20} />
                </button>
              )}
            </Setting>
          </section>
          <section className={`card ${css.form}`}>
            <h2 className="heading">{say({ hi: "नई रचनाओं के लिए", en: "For new writing" })}</h2>
            <Field label={say({ hi: "लेखक", en: "Author" })} value={settings.author ?? ""} onSave={author => void set({ author })} help={say({ hi: "हर नई रचना पर यही नाम रहेगा।", en: "Every new piece carries this name." })} />
            <Field label={say({ hi: "स्थान", en: "Place" })} value={settings.place ?? ""} onSave={place => void set({ place })} help={say({ hi: "जहाँ आप लिखते हैं, जैसे “वाराणसी”।", en: "Where you write, such as “Varanasi”." })} />
            <Setting name={{ hi: "शब्दों का जोड़", en: "How words are joined" }} help={{ hi: "पाठों के साथ: सन्धि के पाठ पूरे होने तक शब्द अलग रहते हैं।", en: "With the lessons: words stay apart until you have done the lessons on sandhi." }}>
              {label => <Choice<Joining> label={label} look="chips" value={settings.style ?? "lessons"} options={options(["lessons", "पाठों के साथ", "With the lessons"], ["simple", "सरल", "Simple"], ["lasting", "स्थायी", "Lasting"], ["traditional", "पारंपरिक", "Traditional"])} onChange={v => void set({ style: v === "lessons" ? null : v })} />}
            </Setting>
            <Field label={say({ hi: "सहेजी प्रतियों का फ़ोल्डर", en: "Folder for exported copies" })} value={settings.export_folder ?? ""} placeholder={page?.packages} maxLength={1000} onSave={export_folder => void set({ export_folder })} />
          </section>
        </div>
        <div className="stack">
          <Preview size={settings.text_size} />
          <section className="card">
            <span className={css.lock}><Icon name="lock" /></span>
            <h2 className="heading">{say({ hi: "सब इसी कंप्यूटर पर", en: "Only on this computer" })}</h2>
            <p className={css.local}>{say({ hi: "न खाता चाहिए, न इंटरनेट। आपकी रचनाएँ और प्रगति यहीं रहती हैं।", en: "No account or internet needed. Your writing and progress stay here." })}</p>
          </section>
          <section className="card">
            <Rows lines>
              <Row icon="keyboard" title={say({ hi: "कीबोर्ड से काम करें", en: "Keyboard shortcuts" })} more={say({ hi: "सारी कुंजियाँ", en: "All keys" })} to="/settings/keys" />
              <Row icon="library" title={say({ hi: "स्रोत और अनुमतियाँ", en: "Sources and licences" })} more={say({ hi: "जिनके काम पर यह बना है", en: "Whose work this stands on" })} to="/settings/sources" />
              <Row icon="learn" title={say({ hi: "अपना स्तर जानें", en: "Find your level" })} more={say({ hi: "कौन-सा पाठ पहला हो", en: "Which lesson to begin with" })} to="/start/level" />
            </Rows>
          </section>
        </div>
      </div>
    </Page>
  );
}

function Setting({ name, help, children }: { name: Bi; help?: Bi; children: (label: string) => ReactNode }) {
  const say = useSay(), id = useId();
  return (
    <div className={css.setting}>
      <p id={id} className={css.name}>{say(name)}</p>
      {children(say(name))}
      {help && <p className={css.help}>{say(help)}</p>}
    </div>
  );
}

const LINE = { slp1: "sItA nadItIraM gacCati.", deva: "सीता नदीतीरं गच्छति।", iast: "sītā nadītīraṃ gacchati." };
function Preview({ size }: { size: number }) {
  const say = useSay();
  return (
    <section className={`card ${css.preview}`}>
      <h2 className="heading">{say({ hi: "अक्षर ऐसे दिखेंगे", en: "Type preview" })}</h2>
      <Sanskrit of={LINE} size="editor" as="p" />
      <p>{say({ hi: "सीता नदी के किनारे जाती है।", en: "Sita goes to the riverbank." })}</p>
      <p className={css.help}>Shobhika · {Math.round((32 * size) / 100)} px</p>
    </section>
  );
}
