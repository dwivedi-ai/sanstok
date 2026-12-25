import { useGet } from "@/api/useGet";
import type { Bi, Example, RuleCard } from "@/api/shapes";
import { ButtonLink } from "@/parts/Button";
import { Chip } from "@/parts/Choice";
import { Notice } from "@/parts/Notice";
import { RichText } from "@/parts/RichText";
import { Row, Rows } from "@/parts/Rows";
import { Line } from "@/parts/Sanskrit";
import { fill, useSay } from "@/text/language";
import { RULES, useEntries } from "./collections";
import { CopyLine, Detail, Part, Proof, Quoted, SaveLine } from "./Detail";
import css from "./Library.module.css";
import { levelName } from "./levels";

/** The topic on which a rule can be practised. They share many names: `case.2` is practised as `case.2.s`, `agree.verb-subject` as `agree.verb`. */
export const topicOf = (rule: string, topics: readonly { id: string }[]): string | undefined =>
  (topics.find(t => t.id === rule) ?? topics.find(t => t.id.startsWith(`${rule}.`) || rule.startsWith(`${t.id}-`)))?.id;

export function Rule({ id }: { id: string }) {
  const loaded = useGet("/library/rules/{rule_id}", { path: { rule_id: id } });
  const missing = loaded.problem?.status === 404 ? { ...loaded, data: null, problem: undefined } : loaded;
  return <Detail of={RULES} title={{ hi: "व्याकरण का नियम", en: "Grammar rule" }} loaded={missing}>{rule => <Card key={rule.id} rule={rule} asked={id} />}</Detail>;
}
function Card({ rule, asked }: { rule: RuleCard; asked: string }) {
  const say = useSay(), topic = topicOf(rule.id, useGet("/drills/topics").data ?? []);
  return (
    <article className={`card ${css.detail}`}>
      <div className={css.head}>
        <h2 className={css.question}>{say(rule.title)}</h2>
        <SaveLine small line={{ place: `/library/rules/${encodeURIComponent(rule.id)}`, name: rule.title, about: RULES.name }} />
        <CopyLine text={[say(rule.title), say(rule.say), ...rule.examples.map(e => e.text.deva)].join("\n")} />
      </div>
      <div className={css.top}>
        <Chip>{say(levelName(rule.level))}</Chip>
        {rule.id !== asked && <span className="small muted">{say(fill({ hi: "सूत्र {id} यहीं समझाया गया है", en: "Sūtra {id} is explained here" }, { id: asked }))}</span>}
      </div>
      <RichText text={rule.say} />
      <Examples tone="good" name={{ hi: "सही", en: "Correct" }} all={rule.examples} />
      <Examples tone="error" name={{ hi: "गलत", en: "Incorrect" }} all={rule.wrong} />
      {rule.detail && <RichText text={rule.detail} />}
      {rule.disputed && <Notice tone="check" title={{ hi: "इस पर मत अलग-अलग हैं", en: "Opinions differ on this" }}><p>{say(rule.disputed)}</p></Notice>}
      {topic && <ButtonLink to={`/practice/${encodeURIComponent(topic)}`} kind="soft" icon="write" wide>{say({ hi: "इसी नियम का अभ्यास", en: "Practise this rule" })}</ButtonLink>}
      {rule.see.length > 0 && <Related ids={rule.see} />}
      {rule.sutra && <Part name={/^\d/.test(rule.id) ? fill({ hi: "पाणिनि का सूत्र {id}", en: "Pāṇini’s sūtra {id}" }, { id: rule.id }) : { hi: "सूत्र", en: "Sūtra" }}><Line of={rule.sutra} size="form" /></Part>}
      <Proof sources={rule.sources} />
    </article>
  );
}
function Examples({ tone, name, all }: { tone: "good" | "error"; name: Bi; all: readonly Example[] }) {
  if (!all.length) return null;
  return (
    <Notice tone={tone} title={name}>
      {all.map((e, i) => <Quoted key={i} example={e} />)}
    </Notice>
  );
}
function Related({ ids }: { ids: readonly string[] }) {
  const rules = useEntries(RULES).data;
  const there = ids.flatMap(id => rules?.find(r => r.id === id) ?? []), say = useSay();
  if (!there.length) return null;
  return (
    <Part name={{ hi: "इससे जुड़े नियम", en: "Related rules" }}>
      <Rows>{there.map(r => <Row key={r.id} icon={RULES.icon} title={"hi" in r.name ? say(r.name) : r.id} to={`/library/rules/${encodeURIComponent(r.id)}`} />)}</Rows>
    </Part>
  );
}
