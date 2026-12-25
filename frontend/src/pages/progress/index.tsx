import type { Progress as ProgressShape, Sample, Skill } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { ButtonLink } from "@/parts/Button";
import { Row, Rows } from "@/parts/Rows";
import { Await, State } from "@/parts/States";
import { Page } from "@/shell/Page";
import { PROGRESS } from "@/shell/sections";
import { count, useSay } from "@/text/language";
import { Chart, type ChartPoint } from "./Chart";
import css from "./Progress.module.css";
import { kindsOfForms, measured } from "./measured";

export default function Progress() {
  const say = useSay(), progress = useGet("/progress");
  return (
    <Page title={PROGRESS.name}>
      <h1 className="display">{say({ hi: "अकेले लेखन की प्रगति", en: "Writing progress" })}</h1>
      <Await of={progress} loading={{ hi: "आँकड़े आ रहे हैं", en: "Reading scores" }}>{data => <Shown data={data} />}</Await>
    </Page>
  );
}

const LAST = 6;
function Shown({ data }: { data: ProgressShape }) {
  const say = useSay();
  const samples = measured(data.samples).slice(-LAST);
  const lessons = data.lessons_done.length;
  return (
    <>
      <p className={css.under}>
        {samples.length > 0
          ? say(count(samples.length, { hi: "15 मिनट वाले पिछले {n} सत्र, बिना मदद के", en: "Your last {n} fifteen-minute sessions, without help" }, { hi: "15 मिनट का एक सत्र, बिना मदद के", en: "One fifteen-minute session, without help" }))
          : say({ hi: "हर दो हफ़्ते में एक बार 15 मिनट बिना मदद के लिखें। यहाँ दिखेगा कि आप कितना आगे बढ़े।", en: "Every two weeks, write for 15 minutes without help. Here you will see how far you have come." })}
      </p>
      {samples.length > 0 ? <Charts samples={samples} /> : (
        <State small icon="timer" title={{ hi: "अभी कोई सत्र नहीं", en: "No session yet" }}>
          <ButtonLink to="/write?alone=1" kind="main" after="arrow">{say({ hi: "अकेले लिखें", en: "Write alone" })}</ButtonLink>
        </State>
      )}
      <div className={`columns ${css.below}`}>
        <Topics skills={data.skills} />
        <section className="card">
          <h2 className="heading">{say({ hi: "अब तक", en: "So far" })}</h2>
          <Rows lines>
            <Row icon="dictionary" title={say(count(data.words_known, { hi: "{n} शब्द", en: "{n} words" }, { hi: "1 शब्द", en: "1 word" }))} more={say({ hi: "जो आप जानते हैं", en: "Known vocabulary" })} to="/practice" />
            <Row icon="learn" title={say(count(lessons, { hi: "{n} पाठ", en: "{n} lessons" }, { hi: "1 पाठ", en: "1 lesson" }))} more={say({ hi: "पूरे हुए", en: "Completed" })} to="/learn" />
          </Rows>
        </section>
      </div>
    </>
  );
}

function Charts({ samples }: { samples: Sample[] }) {
  const say = useSay();
  const of = (value: (s: Sample) => number | null | undefined): ChartPoint[] => samples.flatMap(s => {
    const v = value(s);
    return v === null || v === undefined ? [] : [{ when: s.started, value: v }];
  });
  return (
    <div className={css.charts}>
      <Chart name={{ hi: "गति", en: "Speed" }} unit={{ hi: "शब्द/मिनट", en: "words/min" }} colour="accent" points={of(s => s.words_per_minute)} show={v => String(Math.round(v * 10) / 10)} />
      <Chart name={{ hi: "शुद्धता", en: "Accuracy" }} unit={{ hi: "बिना गलती के शब्द", en: "words without a mistake" }} colour="good" points={of(s => s.accuracy)} show={v => `${Math.round(v * 100)}%`} />
      <Chart name={{ hi: "विविधता", en: "Range" }} unit={{ hi: "तरह के रूप", en: "kinds of forms" }} colour="check" points={of(kindsOfForms)} show={v => String(v)} />
      <p className="sr-only">{say({ hi: "हर चार्ट के आँकड़े उसकी तालिका में भी हैं।", en: "The numbers of each chart are also in its table." })}</p>
    </div>
  );
}

/** The weakest first, as the program sorts them. */
function Topics({ skills }: { skills: Skill[] }) {
  const say = useSay();
  const strong = 0.8;
  return (
    <section className="card">
      <h2 className="heading">{say({ hi: "विषय के अनुसार", en: "By topic" })}</h2>
      {skills.length === 0 ? <p className={css.none}>{say({ hi: "पहले पाठ के बाद यहाँ दिखेगा कि क्या आता है और किसका अभ्यास चाहिए।", en: "After your first lesson you will see here what you know and what needs practice." })}</p> : (
        <Rows>
          {skills.slice(0, 8).map(s => (
            <Row key={s.id} icon={s.strength >= strong ? "done" : "write"} tone={s.strength >= strong ? "good" : "accent"} title={say(s.title)} more={<>{say(s.strength >= strong ? { hi: "मज़बूत", en: "Strong" } : { hi: "अभ्यास करें", en: "Practise" })} · {Math.round(s.strength * 100)}%</>} after="arrow" to={`/practice/${encodeURIComponent(s.id)}`} />
          ))}
        </Rows>
      )}
    </section>
  );
}
